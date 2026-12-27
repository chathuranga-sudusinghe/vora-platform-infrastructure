# Copyright 2026 Chathuranga Sudusinghe
# SPDX-License-Identifier: Apache-2.0
"""Regression tests for the Terraform checks and the CI quality gate.

The tests import terraform_checks.py and run the gate script taken from
.github/workflows/ci.yml, so they cover the code that CI uses. They also run
test_pipeline.py, which covers the release and drift workflows. The stacks are
synthetic, need no providers and never contact AWS.

Run from the repository root:
    python3 -I tests/ci/test_ci.py
Set TERRAFORM to a path to use another Terraform version.
"""
import contextlib
import fcntl
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import threading
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WORKFLOW = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
TERRAFORM = shutil.which(os.environ.get("TERRAFORM", "terraform"))

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("terraform_checks", HERE / "terraform_checks.py")
checks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)

MAIN = 'terraform {\n  required_version = ">= 1.11"\n}\n\noutput "x" {\n  value = "a"\n}\n'
STACK = {"s/main.tf": MAIN, "s/.terraform.lock.hcl": "# synthetic\n"}
MODULE = {"modules/m/main.tf": MAIN, "modules/m/.terraform.lock.hcl": "# synthetic\n"}
NO_RUNS = "variables {\n}\n"


def run_block(name, expected="a"):
    return (
        f'run "{name}" {{\n  command = plan\n  assert {{\n    condition     = output.x == "{expected}"\n'
        '    error_message = "x is wrong"\n  }\n}\n'
    )


GOOD = run_block("one") + run_block("two")
BROKEN = 'run "broken" {\n  variables {\n    y = output.missing\n  }\n}\n'
JSON_TEST = json.dumps({"run": {"j": {"command": "plan", "assert": {
    "condition": '${output.x == "a"}', "error_message": "x is wrong"}}}})


class Case(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="t-", dir=checks.local_scratch())
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def write(self, files):
        for name, text in files.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")

    def check(self, files, terraform=TERRAFORM, **options):
        """Return the exit status and output of the checks for synthetic files."""
        self.write(files)
        output = io.StringIO()
        with contextlib.redirect_stdout(output), mock.patch.object(checks.subprocess, "run", self.quiet_run):
            try:
                checks.check_all(self.root, list(files), terraform, **options)
            except checks.CheckFailed as error:
                return error.status, f"{output.getvalue()}{error}"
        return 0, output.getvalue()

    def repository(self, files, exclude="", excluded_globally=""):
        """Create a minimal synthetic Git repository without commits, and hide the settings of the user from Git."""
        root = self.root / "repository"
        for name in ("objects", "refs", "info"):
            (root / ".git" / name).mkdir(parents=True)
        self.write({
            "repository/.git/HEAD": "ref: refs/heads/synthetic\n",
            "repository/.git/info/exclude": exclude,
            "global/ignore": excluded_globally,
            "global/config": f'[core]\n\texcludesFile = "{self.root}/global/ignore"\n',
            **{f"repository/{name}": text for name, text in files.items()},
        })
        settings = {"GIT_CONFIG_GLOBAL": str(self.root / "global/config"), "GIT_CONFIG_NOSYSTEM": "1"}
        patch = mock.patch.dict(os.environ, settings)
        patch.start()
        self.addCleanup(patch.stop)
        return root

    def fake(self, script, output=b""):
        """Return a stand-in for Terraform that runs a shell script. "$OUT" holds the test results."""
        path = self.root / "terraform"
        (self.root / "output").write_bytes(output)
        path.write_text(f'#!/bin/sh\nOUT="{self.root}/output"\n{script}\n', encoding="utf-8")
        path.chmod(0o755)
        return str(path)

    @staticmethod
    def quiet_run(*args, run=subprocess.run, **options):
        return run(*args, **{"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, **options})


class RealTerraform(Case):
    """Synthetic stacks, tested with the installed Terraform."""

    def setUp(self):
        super().setUp()
        self.assertIsNotNone(TERRAFORM, "Terraform was not found")

    def accepts(self, files):
        status, output = self.check(files)
        self.assertEqual(status, 0, output)

    def rejects(self, files, reason):
        status, output = self.check(files)
        self.assertEqual(status, 1, output)
        self.assertIn(reason, output)

    def test_accepts_supported_layouts(self):
        for name, files in {
            "one stack": STACK | {"s/tests/a.tftest.hcl": GOOD},
            "stack and module": STACK | MODULE | {"s/tests/a.tftest.hcl": GOOD, "modules/m/tests/a.tftest.hcl": GOOD},
            "tests beside the code and in JSON": STACK | {"s/a.tftest.hcl": GOOD, "s/tests/b.tftest.json": JSON_TEST},
        }.items():
            with self.subTest(name):
                self.accepts(files)

    def test_accepts_stack_at_repository_root(self):
        self.accepts({"main.tf": MAIN, ".terraform.lock.hcl": "# synthetic\n", "tests/a.tftest.hcl": GOOD})

    def test_terraform_itself_accepts_zero_tests(self):
        """Shows why the exit status is not enough. Revisit the checks if this changes."""
        self.write(STACK)
        result = subprocess.run([TERRAFORM, "test"], cwd=self.root / "s", env=checks.make_environment(self.root),
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0)
        self.assertIn("0 passed", result.stdout)

    def test_rejects_zero_tests(self):
        for name, tests in {
            "no test files": {},
            "test file without runs": {"s/tests/a.tftest.hcl": NO_RUNS},
            "one of two files without runs": {"s/tests/a.tftest.hcl": GOOD, "s/tests/b.tftest.hcl": NO_RUNS},
            "tests only in a subdirectory": {"s/tests/unit/a.tftest.hcl": GOOD},
        }.items():
            with self.subTest(name):
                self.root = Path(tempfile.mkdtemp(dir=self.root))
                self.rejects(STACK | tests, "No tests ran")

    def test_rejects_test_files_that_terraform_ignores(self):
        for name in ("s/tests/unit/b.tftest.hcl", "other/tests/b.tftest.hcl"):
            with self.subTest(name):
                self.rejects(STACK | {"s/tests/a.tftest.hcl": GOOD, name: GOOD}, name)

    def test_rejects_failed_and_skipped_tests(self):
        for name, test, expected in (
            ("failed", GOOD + run_block("bad", "b"), "2 passed, 1 failed"),
            ("skipped after an error", BROKEN + GOOD, "2 skipped"),
        ):
            with self.subTest(name):
                status, output = self.check(STACK | {"s/tests/a.tftest.hcl": test})
                self.assertEqual(status, 1, output)
                self.assertIn(expected, output)
                self.assertIn("terraform test failed", output)

    def test_rejects_failure_in_second_stack(self):
        files = STACK | MODULE | {"modules/m/tests/a.tftest.hcl": GOOD, "s/tests/a.tftest.hcl": run_block("bad", "b")}
        self.rejects(files, "s: terraform test failed")

    def test_rejects_invalid_test_file(self):
        self.rejects(STACK | {"s/tests/a.tftest.hcl": 'run "x" {'}, "terraform init failed")

    def test_rejects_missing_lock_file(self):
        self.rejects({"s/main.tf": MAIN, "s/tests/a.tftest.hcl": GOOD}, "no dependency lock file")

    def test_validates_new_files_and_skips_excluded_files(self):
        """Uses real Git and a repository in which nothing is staged. The excluded files would stop Terraform."""
        broken = ["ignored.tf", "s/nested.tf", "local.tf", "global.tf"]
        root = self.repository(STACK | {"s/tests/a.tftest.hcl": GOOD, **dict.fromkeys(broken, "broken {")} | {
            ".gitignore": "/ignored.tf\n", "s/.gitignore": "nested.tf\n"},
            exclude="local.tf\n", excluded_globally="global.tf\n")
        files = checks.list_files(root) + checks.untracked_files(root)
        self.assertEqual(sorted(files), sorted([*STACK, "s/tests/a.tftest.hcl", ".gitignore", "s/.gitignore"]))
        with contextlib.redirect_stdout(io.StringIO()), mock.patch.object(checks.subprocess, "run", self.quiet_run):
            checks.check_all(root, files, TERRAFORM)

    def test_accepts_templates_and_test_fixtures(self):
        main = MAIN.replace('"a"', 'templatefile("${path.module}/templates/x.tftpl", {})')
        test = GOOD.replace('output.x == "a"', 'output.x == file("tests/fixtures/x.txt")')
        self.accepts({"s/main.tf": main, "s/.terraform.lock.hcl": "# synthetic\n", "s/tests/a.tftest.hcl": test,
                      "s/templates/x.tftpl": "a", "s/tests/fixtures/x.txt": "a"})

    def test_ignores_the_configuration_of_the_user(self):
        """Terraform warns about the broken files if it reads them."""
        self.write({"user/.terraformrc": "broken {", "user/.terraform.d/x.tfrc": "broken {", "other.rc": "broken {"})
        home = {"HOME": str(self.root / "user")}
        other = str(self.root / "other.rc")
        for extra in (home, home | {"TF_CLI_CONFIG_FILE": other}, home | {"TERRAFORM_CONFIG": other}):
            with self.subTest(extra), mock.patch.dict(os.environ, extra):
                work = Path(tempfile.mkdtemp(dir=self.root))
                for env, warns in ((None, True), (checks.make_environment(work), False)):
                    result = subprocess.run([TERRAFORM, "validate"], cwd=work, env=env, capture_output=True, text=True)
                    self.assertEqual("problems with the CLI configuration" in result.stdout + result.stderr, warns, result)


class Discovery(Case):
    def test_no_stack(self):
        self.assertEqual(self.check({"README.md": "x"})[0], 1)

    def test_real_git_listing(self):
        """Uses the real repository. Ignored files must not be listed."""
        ignored = self.root / "main.tf"
        ignored.write_text(MAIN, encoding="utf-8")
        name = str(ignored.relative_to(ROOT))
        self.assertEqual(subprocess.run(["git", "check-ignore", "-q", name], cwd=ROOT).returncode, 0)
        files = checks.list_files(ROOT)
        self.assertNotIn(name, files + checks.untracked_files(ROOT))
        self.assertFalse([item for item in files if item.startswith("tmp/")])
        stack = "infra/terraform/bootstrap"
        self.assertIn(stack, checks.find_stacks(files))
        for item in ("main.tf", ".terraform.lock.hcl", "tests/bootstrap.tftest.hcl"):
            self.assertIn(f"{stack}/{item}", files)

    def test_git_failure_is_not_hidden(self):
        with self.assertRaises(FileNotFoundError):
            checks.list_files(self.root / "missing")
        with mock.patch.dict(os.environ, {"GIT_DIR": str(self.root / "missing")}):
            with self.assertRaises(subprocess.CalledProcessError):
                checks.list_files(ROOT)

    def test_finds_untracked_files(self):
        """A new file is found with real Git, unless the repository ignores it."""
        self.write({"new.tf": MAIN})
        # With an empty index, Git sees every file in the repository as new.
        with mock.patch.dict(os.environ, {"GIT_INDEX_FILE": str(self.root / "no-index")}):
            files = checks.untracked_files(ROOT)
        self.assertIn("infra/terraform/bootstrap/main.tf", files)
        self.assertIn("tests/ci/test_ci.py", files)
        self.assertFalse([name for name in files if name.startswith("tmp/")])

    def main(self, *arguments, untracked=()):
        """Run main() without Terraform. Return its status, its output and the arguments of check_all()."""
        output = io.StringIO()
        output.reconfigure = lambda **_: None
        with mock.patch.multiple(checks, check_all=mock.DEFAULT, shared_cache=lambda: "cache", local_scratch=lambda: "local",
                                 list_files=lambda _: list(STACK), untracked_files=lambda _: list(untracked)) as mocks:
            with mock.patch.object(sys, "argv", ["x", "--terraform", sys.executable, *arguments]):
                with contextlib.redirect_stdout(output):
                    status = checks.main()
        return status, output.getvalue(), mocks["check_all"].call_args

    def test_reports_and_includes_untracked_files(self):
        status, output, call = self.main(untracked=["s/tests/a.tftest.hcl", "x/b.tftest.hcl", "s/notes.txt"])
        self.assertEqual(status, 0)
        self.assertIn("s/tests/a.tftest.hcl", call.args[1])
        self.assertIn("::warning::s/tests/a.tftest.hcl is not tracked", output)
        self.assertIn("::warning::x/b.tftest.hcl is not tracked", output)
        self.assertNotIn("notes.txt", output)

    def test_selects_scratch_and_cache(self):
        runner = {"RUNNER_TEMP": str(self.root), "GITHUB_ACTIONS": "true"}
        with mock.patch.dict(os.environ, runner):
            self.assertEqual(self.main()[2].args[-2:], ("local", "cache"))
            self.assertEqual(self.main("--github-runner")[2].args[-2:], (self.root, None))
        with mock.patch.dict(os.environ, runner | {"GITHUB_ACTIONS": ""}):
            status, output, call = self.main("--github-runner")
        self.assertEqual((status, call), (1, None))
        self.assertIn("works only in GitHub Actions", output)

    def copy(self, files, stacks):
        """Copy files and return the copied paths."""
        target = Path(tempfile.mkdtemp(dir=self.root)) / "copy"
        checks.copy_stacks(self.root, files, stacks, target)
        return {str(path.relative_to(target)) for path in target.rglob("*") if path.is_file()}

    def test_copies_only_terraform_inputs(self):
        inputs = {"main.tf", "b.tf.json", ".terraform.lock.hcl", "x.tftpl", "templates/y.tftpl", "a.tftest.hcl",
                  "tests/b.tftest.json", "tests/m.tfmock.hcl", "tests/fixtures/x.json"}
        others = {"README.md", "notes.json", "docs/a.md", "src/app.py", "tests/ci/test_ci.py", "tests/run.sh",
                  "templates/x.sh", ".github/workflows/ci.yml", "data/fixtures/x.json"}
        for stack in (".", "s"):
            with self.subTest(stack):
                prefix = "" if stack == "." else "s/"
                listed = {prefix + name for name in inputs | others} | {"outside.txt"}
                self.write(dict.fromkeys(listed, "x"))
                self.assertEqual(self.copy(sorted(listed), [stack]), {prefix + name for name in inputs})

    def test_does_not_copy_unlisted_files(self):
        self.write(STACK | {"s/terraform.tfstate": "{}", "s/.terraform/terraform.tfstate": "{}", "s/local.tf": MAIN})
        self.assertEqual(self.copy(list(STACK), ["s"]), set(STACK))

    def test_rejects_protected_files_before_reading(self):
        """The files do not exist, so any attempt to read them raises another error."""
        for name in ("s/terraform.tfstate", "s/terraform.tfstate.backup", "s/x.tfplan", "s/x.auto.tfvars", "s/x.tfvars.json",
                     "s/backend.tfbackend", "s/.terraform/x", "s/tests/fixtures/key.pem", "s/tests/fixtures/X.TFSTATE",
                     ".env", "docs/.env.local", ".aws/config", "home/.aws/credentials", ".terraformrc"):
            with self.subTest(name), mock.patch.object(checks.shutil, "copyfile") as copyfile:
                with self.assertRaisesRegex(checks.CheckFailed, "must not be in the repository"):
                    checks.copy_stacks(self.root, [*STACK, name], ["s"], self.root / "copy")
                copyfile.assert_not_called()
        self.assertFalse(checks.is_protected(".env.example"))
        self.assertFalse(checks.is_protected("s/backend.tfbackend.example"))

    def test_rejects_symbolic_links(self):
        self.write(STACK | {"outside/secret.tf": MAIN, "outside/a.tftest.hcl": GOOD})
        (self.root / "s/link.tf").symlink_to("../outside/secret.tf")
        (self.root / "s/dangling.tf").symlink_to("missing")
        (self.root / "s/tests").symlink_to("../outside")
        (self.root / "linked").symlink_to("s")
        for name, stack in (("s/link.tf", "s"), ("s/dangling.tf", "s"), ("s/tests", "s"), ("s/tests/a.tftest.hcl", "s"),
                            ("linked/main.tf", "linked"), ("s/link.tf", ".")):
            with self.subTest(name, stack=stack), mock.patch.object(checks.shutil, "copyfile") as copyfile:
                with self.assertRaisesRegex(checks.CheckFailed, "symbolic link"):
                    checks.copy_stacks(self.root, ["s/main.tf", name], ["s", stack], self.root / "copy")
                copyfile.assert_not_called()

    def test_rejects_missing_and_special_files(self):
        self.write(STACK)
        os.mkfifo(self.root / "s/pipe.tf")
        for name in ("s/deleted.tf", "s/pipe.tf"):
            with self.subTest(name), self.assertRaisesRegex(checks.CheckFailed, "missing from the working tree"):
                checks.copy_stacks(self.root, [*STACK, name], ["s"], self.root / "copy")


class Boundaries(Case):
    """Scratch folder, environment and provider cache."""

    def test_local_scratch_ignores_runner_temp(self):
        with mock.patch.dict(os.environ, {"RUNNER_TEMP": str(self.root), "GITHUB_ACTIONS": "true"}):
            self.assertEqual(checks.local_scratch(), ROOT / "tmp")
            status, output = self.check(STACK | {"s/" + FILE: GOOD}, self.fake('pwd > "$OUT.pwd"; exit 3'))
        self.assertEqual(status, 3, output)
        folder = Path((self.root / "output.pwd").read_text().strip())
        self.assertEqual(folder.parents[2], ROOT / "tmp")
        self.assertFalse(folder.parents[1].exists(), "The temporary folder was not removed")

    def test_local_scratch_rejects_unsafe_folders(self):
        (self.root / "outside").mkdir()
        (self.root / "tmp").symlink_to("outside")
        with self.assertRaisesRegex(checks.CheckFailed, "symbolic link"):
            checks.local_scratch(self.root)
        with mock.patch.object(checks.Path, "mkdir") as mkdir:
            with self.assertRaisesRegex(checks.CheckFailed, "does not apply"):
                checks.local_scratch(ROOT / "docs")
        mkdir.assert_not_called()

    def test_local_scratch_requires_the_rule_of_the_repository(self):
        for name, ignore, exclude, everywhere, accepted in (
            ("the rule", "/tmp/\n", "", "", True),
            ("the rule and others", "*.log\n/tmp/\n", "tmp\n", "/tmp/\n", True),
            ("no rule", "", "", "", False),
            ("only this clone", "", "/tmp/\n", "", False),
            ("only this user", "", "", "/tmp/\n", False),
            ("another rule", "*\n", "", "", False),
            ("a rule for every tmp folder", "/tmp/\ntmp/\n", "", "", False),
            ("the rule is reversed", "/tmp/\n!/tmp/\n", "", "", False),
        ):
            with self.subTest(name):
                self.root = Path(tempfile.mkdtemp(dir=self.root))
                root = self.repository({".gitignore": ignore}, exclude, everywhere)
                if accepted:
                    self.assertEqual(checks.local_scratch(root), root / "tmp")
                else:
                    self.assertRaisesRegex(checks.CheckFailed, "rule", checks.local_scratch, root)
                self.assertEqual((root / "tmp").exists(), accepted)

    def test_runner_scratch(self):
        (self.root / "link").symlink_to(".")
        for folder, github, accepted in (
            (self.root, "true", True), (self.root, "", False), ("", "true", False), ("tmp", "true", False),
            (self.root / "missing", "true", False), (self.root / "link", "true", False),
            (self.root / "link/..", "true", False),
        ):
            environment = {"RUNNER_TEMP": str(folder), "GITHUB_ACTIONS": github}
            with self.subTest(environment), mock.patch.dict(os.environ, environment):
                if accepted:
                    self.assertEqual(checks.runner_scratch(), folder)
                else:
                    self.assertRaises(checks.CheckFailed, checks.runner_scratch)

    def test_shared_cache(self):
        cache = self.root / ".terraform.d/plugin-cache"
        with mock.patch.dict(os.environ, {"HOME": str(self.root)}):
            self.assertRaises(checks.CheckFailed, checks.shared_cache)
            cache.mkdir(parents=True)
            self.assertEqual(checks.shared_cache(), cache)
            cache.rmdir()
            cache.symlink_to(self.root)
            self.assertRaises(checks.CheckFailed, checks.shared_cache)

    def test_environment_keeps_only_what_terraform_needs(self):
        extra = {"AWS_PROFILE": "x", "AWS_ACCESS_KEY_ID": "x", "TF_CLI_ARGS_test": "-filter=x", "GITHUB_TOKEN": "x",
                 "TF_PLUGIN_CACHE_MAY_BREAK_DEPENDENCY_LOCK_FILE": "1", "TF_REATTACH_PROVIDERS": "{}",
                 "TF_TOKEN_app_terraform_io": "x", "TERRAFORM_CONFIG": "x", "XDG_DATA_HOME": "x"}
        with mock.patch.dict(os.environ, extra | {"HOME": "/x", "TF_CLI_CONFIG_FILE": "/x", "TF_PLUGIN_CACHE_DIR": "/x"}):
            env = checks.make_environment(self.root, self.root / "cache")
        self.assertFalse(extra.keys() & env.keys())
        self.assertEqual(env["AWS_SHARED_CREDENTIALS_FILE"], os.devnull)
        self.assertEqual(env["TF_PLUGIN_CACHE_DIR"], str(self.root / "cache"))
        self.assertEqual(env["HOME"], str(self.root / "home"))
        self.assertEqual(env["TMPDIR"], str(self.root))
        config = Path(env["TF_CLI_CONFIG_FILE"])
        self.assertEqual(config.parent, self.root)
        self.assertEqual(config.read_text(encoding="utf-8").split(),
                         "disable_checkpoint = true provider_installation { direct {} }".split())

    def test_initialization_is_readonly_and_without_a_backend(self):
        terraform = self.fake('echo "$@" >> "$OUT.log"; [ "$TF_CLI_CONFIG_FILE" = "$TMPDIR/terraform.rc" ] || exit 9; '
                              '[ "$1" != test ] || cat "$OUT"', results())
        self.assertEqual(self.check(STACK | {"s/" + FILE: GOOD}, terraform)[0], 0)
        self.assertEqual((self.root / "output.log").read_text().splitlines(),
                         ["init -backend=false -lockfile=readonly -input=false", "validate", "test -json"])

    def test_runs_wait_for_each_other(self):
        cache = self.root / "cache"
        cache.mkdir()
        probe = f'"{sys.executable}" -I -c "import fcntl, os; ' \
                f"fcntl.flock(os.open('{cache}', os.O_RDONLY), fcntl.LOCK_EX | fcntl.LOCK_NB)" '" 2> /dev/null'
        # Each command fails if another process can lock the cache while it runs.
        terraform = self.fake(f'touch "$OUT.started"; if {probe}; then exit 9; fi\n[ "$1" != test ] || cat "$OUT"',
                              results())
        done = []
        other = os.open(cache, os.O_RDONLY)
        self.addCleanup(os.close, other)
        fcntl.flock(other, fcntl.LOCK_EX)
        waiting = threading.Event()
        flock = fcntl.flock

        def observed(folder, operation):
            if not operation & fcntl.LOCK_NB:
                waiting.set()
            return flock(folder, operation)

        with mock.patch.object(checks.fcntl, "flock", observed):
            run = threading.Thread(
                target=lambda: done.append(self.check(STACK | {"s/" + FILE: GOOD}, terraform, cache=cache)), daemon=True)
            run.start()
            self.assertTrue(waiting.wait(20), "The run did not wait")
            self.assertFalse((self.root / "output.started").exists())
            flock(other, fcntl.LOCK_UN)
            run.join(20)
        self.assertEqual([status for status, _ in done], [0], done)
        self.assertIn("Waiting for another run", done[0][1])
        flock(other, fcntl.LOCK_EX | fcntl.LOCK_NB)  # Free again.
        self.assertEqual(list(cache.iterdir()), [])


FILE = "tests/a.tftest.hcl"


def message(kind, value):
    return json.dumps({"@message": kind, "type": kind, kind: value}) + "\n"


def results(plan=None, runs=(("one", "pass"), ("two", "pass")), summary=("pass", 2, 0, 0, 0), version="1.17.3",
            files=((FILE, "pass"),)):
    """Return synthetic "terraform test -json" output."""
    messages = [{"type": "version", "terraform": version}]
    messages.append({"type": "test_abstract", "test_abstract": {FILE: ["one", "two"]} if plan is None else plan})
    messages += [{"type": "test_run", "test_run": {"path": FILE, "run": run, "progress": "starting"}} for run, _ in runs]
    messages += [{"type": "test_run", "test_run": {"path": FILE, "run": run, "progress": "complete", "status": status}}
                 for run, status in runs]
    messages += [{"type": "test_file", "test_file": {"path": path, "progress": "complete", "status": status}}
                 for path, status in files]
    names = ("status", "passed", "failed", "errored", "skipped")
    messages.append({"type": "test_summary", "test_summary": dict(zip(names, summary))})
    return "".join(json.dumps({"@message": item["type"], **item}) + "\n" for item in messages).encode()


class Results(Case):
    def test_accepts_complete_results(self):
        self.assertEqual(checks.check_results(results(), "1.17.3"), [FILE])
        self.assertEqual(checks.check_results(results()), [FILE])

    def test_rejects_incomplete_or_inconsistent_results(self):
        good = results()
        lines = good.splitlines(keepends=True)
        for name, output in {
            "empty": b"",
            "plain text": b"Success! 2 passed, 0 failed.\n",
            "not objects": b"[1]\n",
            "invalid bytes": good + b"\xff\n",
            "invalid bytes in a message": good + b'{"type": "log", "@message": "\xff"}\n',
            "deep nesting": good + b"[" * 200000 + b"\n",
            "message without a type": good + b"{}\n",
            "repeated key": good.replace(b'"passed": 2', b'"passed": 9, "passed": 2'),
            "cut off": good[:-20],
            "text after the summary": good + b"panic: x\n",
            "missing version": b"".join(lines[1:]),
            "missing plan": b"".join(lines[:1] + lines[2:]),
            "missing summary": b"".join(lines[:-1]),
            "repeated summary": good + lines[-1],
            "null summary": b"".join(lines[:-1]) + message("test_summary", None).encode(),
            "summary without counts": results(summary=("pass",)),
            "counts as text": results(summary=("pass", "2", "0", "0", "0")),
            "count too low": results(summary=("pass", 1, 0, 0, 0)),
            "summary reports a skipped test": results(summary=("pass", 2, 0, 0, 1)),
            "zero tests": results(plan={}, runs=(), summary=("pass", 0, 0, 0, 0)),
            "file without runs": results(plan={FILE: None}, runs=(), summary=("pass", 0, 0, 0, 0)),
            "skipped test": results(runs=(("one", "pass"), ("two", "skip")), summary=("pass", 1, 0, 0, 1)),
            "failed test": results(runs=(("one", "pass"), ("two", "fail")), summary=("fail", 1, 1, 0, 0)),
            "test with an error": results(runs=(("one", "pass"), ("two", "error")), summary=("error", 1, 0, 1, 0)),
            "unfinished test": results(runs=(("one", "pass"),)),
            "unplanned test": results(runs=(("one", "pass"), ("two", "pass"), ("three", "pass"))),
            "other version": results(version="1.11.0"),
            "version is not text": results(version=1.17),
            "plan is a list": results(plan=[FILE]),
            "plan with text instead of a run list": results(
                plan={FILE: "ab"}, runs=(("a", "pass"), ("b", "pass"))),
            "plan with an object instead of a run list": results(plan={FILE: {"one": 1, "two": 2}}),
            "plan with a run that is not text": results(plan={FILE: ["one", 2]}),
            "plan with a list as a run": results(plan={FILE: [["one"], ["two"]]}),
            "plan with an empty run name": results(plan={FILE: ["one", ""]}, runs=(("one", "pass"), ("", "pass"))),
            "planned and completed runs repeated": results(
                plan={FILE: ["one", "one"]}, runs=(("one", "pass"), ("one", "pass"))),
            "completed run repeated": results(runs=(("one", "pass"), ("two", "pass"), ("two", "pass"))),
            "run result is not an object": good + message("test_run", "one").encode(),
            "run result without a run name": good + message(
                "test_run", {"path": FILE, "progress": "starting"}).encode(),
            "file result with a path that is not text": good + message(
                "test_file", {"path": [FILE], "progress": "starting"}).encode(),
            "run result without progress": good + message("test_run", {"path": FILE, "run": "one"}).encode(),
            **{f"{kind} progress {value!r}": good + message(kind, {"path": FILE, **run, "progress": value}).encode()
               for kind, run in (("test_run", {"run": "one"}), ("test_file", {}))
               for value in ("bogus", "Complete", "", None, 1, True, ["starting"], {"complete": 1})},
            "file progress that Terraform does not write": good + message(
                "test_file", {"path": FILE, "progress": "running"}).encode(),
            "status before completion": good + message(
                "test_run", {"path": FILE, "run": "one", "progress": "running", "status": "fail"}).encode(),
            "elapsed time is not a whole number": good + message(
                "test_run", {"path": FILE, "run": "one", "progress": "running", "elapsed": 1.5}).encode(),
            **{f"number {value} in {place}": output.replace(b"NUMBER", value.encode())
               for value in ("NaN", "Infinity", "-Infinity", "1e999", "-1e999")
               for place, output in (
                   ("another message", good + b'{"type": "log", "value": [{"x": NUMBER}]}\n'),
                   ("a result", good.replace(b'"progress": "starting"', b'"progress": "starting", "x": NUMBER')),
                   ("the summary", good.replace(b'"failed": 0', b'"failed": NUMBER')))},
            "unplanned test started": good + message(
                "test_run", {"path": FILE, "run": "three", "progress": "starting"}).encode(),
            "missing file result": results(files=()),
            "failed file result": results(files=((FILE, "error"),)),
            "repeated file result": results(files=((FILE, "pass"),) * 2),
            "unplanned file result": results(files=((FILE, "pass"), ("b.tftest.hcl", "pass"))),
            "summary is a list": good.replace(lines[-1], message("test_summary", ["pass", 2, 0, 0, 0]).encode()),
            "floating-point count": results(summary=("pass", 2.0, 0, 0, 0)),
            "floating-point zero": results(summary=("pass", 2, 0.0, 0, 0)),
            "Boolean zero": results(summary=("pass", 2, 0, False, 0)),
            "Boolean one": results(plan={FILE: ["one"]}, runs=(("one", "pass"),), summary=("pass", True, 0, 0, 0)),
            "negative count": results(summary=("pass", 2, 0, 0, -1)),
            "summary status is not pass": results(summary=("fail", 2, 0, 0, 0)),
        }.items():
            with self.subTest(name), self.assertRaises(checks.CheckFailed):
                checks.check_results(output, "1.17.3")

    def test_accepts_every_progress_value_of_terraform(self):
        output = results() + b'{"type": "log", "value": -1.5e3}\n'
        for value in ("starting", "running", "teardown"):
            output += message("test_run", {"path": FILE, "run": "one", "progress": value, "elapsed": 12}).encode()
        for value in ("starting", "teardown"):
            output += message("test_file", {"path": FILE, "progress": value}).encode()
        self.assertEqual(checks.check_results(output), [FILE])

    def test_accepts_unicode_line_separators_in_text(self):
        """Terraform does not escape U+0085, so it must not split a line."""
        name = "one\u0085two"
        output = json.dumps({"type": "log", "@message": name}, ensure_ascii=False).encode() + b"\n" + results()
        self.assertEqual(checks.check_results(output), [FILE])

    def test_keeps_the_exit_status_of_terraform(self):
        for ending, expected in (("exit 3", 3), ("exit 130", 130), ("kill -TERM $$", 143), ("exit 0", 0)):
            with self.subTest(ending):
                terraform = self.fake(f'[ "$1" = test ] || exit 0\ncat "$OUT"\n{ending}', results())
                status, output = self.check(STACK | {"s/" + FILE: GOOD}, terraform)
                self.assertEqual(status, expected, output)

    def test_unreadable_output_does_not_hide_the_exit_status(self):
        """Runs the script as a separate process with a terminal that shows only ASCII."""
        self.write(STACK | {"s/" + FILE: GOOD})
        script = (
            "import importlib.util, sys\n"
            f"spec = importlib.util.spec_from_file_location('c', {str(HERE / 'terraform_checks.py')!r})\n"
            "c = importlib.util.module_from_spec(spec)\nspec.loader.exec_module(c)\nfrom pathlib import Path\n"
            f"c.ROOT, scratch = Path({str(self.root)!r}), c.local_scratch()\n"
            "c.local_scratch, c.shared_cache, c.untracked_files = lambda: scratch, lambda: None, lambda root: []\n"
            f"c.list_files = lambda root: {[*STACK, 's/' + FILE]!r}\nsys.exit(c.main())\n"
        )
        for name, extra in {
            "invalid bytes": b"\xff\xfe broken\n", "surrogate": b'{"@message": "\\ud800"}\n',
            "not ASCII": '{"@message": "\u00e9"}\n'.encode(), "deep nesting": b"[" * 200000 + b"\n",
        }.items():
            for code in (3, 0):
                with self.subTest(name, code=code):
                    terraform = self.fake(f'[ "$1" = test ] || exit 0\ncat "$OUT"\nexit {code}', extra + results())
                    result = subprocess.run([sys.executable, "-B", "-X", "utf8=0", "-c", script, "--terraform", terraform],
                                            env={"PATH": os.environ["PATH"], "PYTHONIOENCODING": "ascii"},
                                            capture_output=True)
                    # Exit status 0 with results that cannot be read is a failure of its own.
                    self.assertEqual(result.returncode, code or 1, result.stderr)
                    self.assertNotIn(b"Traceback", result.stderr)
                    self.assertIn(b"exit status 3" if code else b"malformed", result.stdout)

    def test_rejects_changed_lock_file(self):
        terraform = self.fake('echo x >> .terraform.lock.hcl\n[ "$1" != test ] || cat "$OUT"', results())
        status, output = self.check(STACK | {"s/" + FILE: GOOD}, terraform)
        self.assertEqual(status, 1)
        self.assertIn("lock file changed", output)


def job(name):
    """Return the text of one workflow job."""
    return re.search(rf"^  {name}:\n(.*?)(?=^  \S|\Z)", WORKFLOW, re.S | re.M).group(1)


JOBS = re.findall(r"^  ([\w-]+):$", WORKFLOW.split("\njobs:\n")[1], re.M)
GATE = job("quality-gate")
REQUIRED = re.search(r"^ +REQUIRED: (.+)$", GATE, re.M).group(1)


class QualityGate(unittest.TestCase):
    def gate(self, needs):
        """Run the script of the gate as written in the workflow."""
        script = textwrap.dedent(re.search(r"^        run: \|\n(.*)", GATE, re.S | re.M).group(1))
        env = {"PATH": os.environ["PATH"], "NEEDS": needs, "REQUIRED": REQUIRED}
        return subprocess.run([sys.executable, "-I", "-c", script], env=env, capture_output=True).returncode

    @staticmethod
    def needs(**changes):
        return {name: {"result": "success", "outputs": {}} for name in REQUIRED.split()} | changes

    def test_accepts_only_success(self):
        self.assertEqual(self.gate(json.dumps(self.needs())), 0)
        for name in REQUIRED.split():
            for result in ("failure", "cancelled", "skipped", "", None):
                with self.subTest(job=name, result=result):
                    self.assertEqual(self.gate(json.dumps(self.needs(**{name: {"result": result}}))), 1)

    def test_rejects_missing_and_unlisted_jobs(self):
        for name in REQUIRED.split():
            with self.subTest(job=name):
                needs = self.needs()
                del needs[name]
                self.assertNotEqual(self.gate(json.dumps(needs)), 0)
                self.assertNotEqual(self.gate(json.dumps(self.needs(**{name: {}}))), 0)
        self.assertNotEqual(self.gate(json.dumps(self.needs(extra={"result": "success"}))), 0)

    def test_rejects_malformed_input(self):
        for text in ("", "{", "{}", "null", "[]"):
            with self.subTest(text):
                self.assertNotEqual(self.gate(text), 0)

    def test_covers_every_job(self):
        needs = re.findall(r"^      - ([\w-]+)$", GATE.split("needs:\n")[1].split("runs-on:")[0], re.M)
        self.assertEqual(sorted(needs), sorted(REQUIRED.split()))
        self.assertEqual(sorted(needs), sorted(set(JOBS) - {"quality-gate"}))
        self.assertIn("\n    if: always()\n", GATE)
        self.assertIn("'Quality gate' || 'Quality gate (push)'", GATE)

    def test_terraform_job_runs_these_checks(self):
        terraform = job("terraform")
        for version in ("1.11.0", "1.17.3"):
            self.assertIn(f"- version: {version}\n", terraform)
        self.assertIn("run: python3 -I tests/ci/test_ci.py\n", terraform)
        command = "python3 -I tests/ci/terraform_checks.py --github-runner --expect-version \"$VERSION\""
        self.assertIn(f"run: {command}\n", terraform)
        self.assertNotIn("continue-on-error", WORKFLOW)


# The tests of the release and drift workflows are in their own file.
spec = importlib.util.spec_from_file_location("test_pipeline", HERE / "test_pipeline.py")
test_pipeline = importlib.util.module_from_spec(spec)
spec.loader.exec_module(test_pipeline)
Commands, Workflows = test_pipeline.Commands, test_pipeline.Workflows


if __name__ == "__main__":
    unittest.main()
