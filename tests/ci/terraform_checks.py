# Copyright 2026 Chathuranga Sudusinghe
# SPDX-License-Identifier: Apache-2.0
"""Validate and test every Terraform stack without AWS access.

CI and local runs use this same script. Every directory with Terraform code is
a stack and needs a lock file and tests.

Only the Terraform inputs of the stacks are copied to a temporary folder, which
is removed afterwards. Terraform therefore never sees state, plans, variables or
backend settings in the working tree, and it runs with its own CLI configuration
and environment. This is not a filesystem or network sandbox.

Run from the repository root:
    python3 -I tests/ci/terraform_checks.py [--terraform PATH] [--expect-version X.Y.Z]
"""
import argparse
import contextlib
import fcntl
import fnmatch
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[2]
LOCK_FILE = ".terraform.lock.hcl"
CODE = (".tf", ".tf.json")
TESTS = (".tftest.hcl", ".tftest.json")
MOCKS = (".tfmock.hcl", ".tfmock.json")
TEMPLATE = ".tftpl"

# The progress values that Terraform 1.11.0 and 1.17.3 write for each kind of result.
PROGRESS = {
    "test_run": ("starting", "running", "teardown", "complete"),
    "test_file": ("starting", "teardown", "complete"),
}

# Files that must never be tracked or copied. Compared in lower case.
PROTECTED = (
    "*.tfstate", "*.tfstate.*", "*.tfplan", "*.plan", "*.tfvars", "*.tfvars.json", "*.tfbackend",
    ".terraformrc", "terraform.rc", "*.tfrc", "*.tfrc.json", "crash.log", "crash.*.log",
    ".env", ".env.*", "*.pem", "*.key", "credentials",
)
PROTECTED_FOLDERS = {".terraform", ".aws", ".ssh"}

# An explicit installation method also turns off the implied local mirrors.
CLI_CONFIG = "disable_checkpoint = true\n\nprovider_installation {\n  direct {}\n}\n"
KEPT_VARIABLES = {
    "PATH", "LANG", "LC_ALL", "SSL_CERT_DIR", "SSL_CERT_FILE",
    "HTTP_PROXY", "HTTPS_PROXY", "NO_PROXY", "http_proxy", "https_proxy", "no_proxy",
}


class CheckFailed(Exception):
    def __init__(self, message, status=1):
        super().__init__(message)
        self.status = status


def list_files(root, *options):
    """Return the paths that "git ls-files" lists in root."""
    listing = subprocess.run(["git", "ls-files", "-z", *options], cwd=root, check=True, stdout=subprocess.PIPE)
    return [os.fsdecode(name) for name in listing.stdout.split(b"\0") if name]


def untracked_files(root):
    """Return new files that none of the standard Git exclusions cover."""
    return list_files(root, "--others", "--exclude-standard")


def find_stacks(files):
    return sorted({str(PurePosixPath(name).parent) for name in files if name.endswith(CODE)})


def is_protected(name):
    path = PurePosixPath(name.lower())
    if path.name == ".env.example":
        return False
    return bool(PROTECTED_FOLDERS & set(path.parts)) or any(fnmatch.fnmatchcase(path.name, item) for item in PROTECTED)


def is_input(name, stacks):
    """Tell whether Terraform needs this file to validate or test a stack."""
    for stack in stacks:
        if not PurePosixPath(name).is_relative_to(stack):
            continue
        path = PurePosixPath(name).relative_to(stack)
        folder = path.parts[:-1]
        if not folder and (path.name == LOCK_FILE or name.endswith((*CODE, *TESTS, *MOCKS, TEMPLATE))):
            return True
        if folder == ("tests",) and name.endswith(TESTS + MOCKS):
            return True
        if folder[:1] == ("templates",) and name.endswith(TEMPLATE) or folder[:2] == ("tests", "fixtures"):
            return True
    return False


def copy_stacks(root, files, stacks, target):
    """Copy the inputs of the stacks. Check every path before reading any file."""
    protected = [name for name in files if is_protected(name)]
    if protected:
        raise CheckFailed(f"State, plans, variables or credentials must not be in the repository: {', '.join(protected)}")
    root = root.resolve()
    for name in files:
        # A linked folder, such as "tests", is listed as one path without its files.
        if any(PurePosixPath(name).is_relative_to(stack) for stack in stacks) and (root / name).resolve() != root / name:
            raise CheckFailed(f"{name} is a symbolic link or leads through one.")
    inputs = [name for name in files if is_input(name, stacks)]
    for name in inputs:
        if not (root / name).is_file():
            raise CheckFailed(f"{name} is missing from the working tree or is not a regular file.")
    for name in inputs:
        (target / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / name, target / name)


def local_scratch(root=ROOT):
    """Return the ignored tmp/ folder of the repository. Never use RUNNER_TEMP here."""
    scratch = root / "tmp"
    if scratch.resolve() != root.resolve() / "tmp":
        raise CheckFailed("tmp/ is a symbolic link.")
    # Ask which rule applies. Settings of one user or clone, and other rules, do not count.
    rule = subprocess.run(["git", "check-ignore", "--verbose", "-z", "--stdin"], cwd=root,
                          input=b"tmp/probe\0", stdout=subprocess.PIPE).stdout.split(b"\0")
    if (rule[0], rule[2:3]) != (b".gitignore", [b"/tmp/"]):
        raise CheckFailed("The /tmp/ rule in the .gitignore file of the repository root does not apply.")
    scratch.mkdir(exist_ok=True)
    return scratch


def runner_scratch():
    """Return the temporary folder of a GitHub Actions runner."""
    scratch = Path(os.environ.get("RUNNER_TEMP", ""))
    if os.environ.get("GITHUB_ACTIONS") != "true":
        raise CheckFailed("--github-runner works only in GitHub Actions.")
    if not scratch.is_absolute() or not scratch.is_dir() or scratch.resolve() != scratch:
        raise CheckFailed("RUNNER_TEMP is not an absolute folder without symbolic links.")
    return scratch


def shared_cache():
    """Return the provider cache that the Owner approved."""
    home = Path.home().resolve()
    cache = home / ".terraform.d/plugin-cache"
    if not cache.is_dir() or cache.resolve() != cache:
        raise CheckFailed(f"The provider cache {cache} does not exist or is a symbolic link.")
    return cache


@contextlib.contextmanager
def cache_lock(cache):
    """Let one run at a time use the cache. The lock is on the folder, so it adds no file."""
    if cache is None:
        yield
        return
    folder = os.open(cache, os.O_RDONLY | os.O_DIRECTORY)
    try:
        try:
            fcntl.flock(folder, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("Waiting for another run that uses the provider cache.", flush=True)
            fcntl.flock(folder, fcntl.LOCK_EX)
        yield
    finally:
        os.close(folder)


def make_environment(work, cache=None):
    """Return variables for Terraform that ignore the user's settings and credentials."""
    (work / "home").mkdir()
    (work / "terraform.rc").write_text(CLI_CONFIG, encoding="utf-8")
    env = {key: value for key, value in os.environ.items() if key in KEPT_VARIABLES} | {
        "AWS_CONFIG_FILE": os.devnull,
        "AWS_EC2_METADATA_DISABLED": "true",
        "AWS_SHARED_CREDENTIALS_FILE": os.devnull,
        "CHECKPOINT_DISABLE": "true",
        "HOME": str(work / "home"),
        "TF_CLI_CONFIG_FILE": str(work / "terraform.rc"),
        "TF_IN_AUTOMATION": "true",
        "TMPDIR": str(work),
    }
    return env | ({"TF_PLUGIN_CACHE_DIR": str(cache)} if cache else {})


def print_results(output):
    """Print the readable part of "terraform test -json" output, whatever it contains."""
    for line in output.splitlines():
        text = line.decode("utf-8", "backslashreplace")
        try:
            message = json.loads(text)
            shown = str(message["@message"])
            if "diagnostic" in message:
                place = message["diagnostic"].get("range") or {}
                start = place.get("start", {}).get("line", "-")
                shown += f"\n  {place.get('filename', '-')}:{start} {message['diagnostic'].get('detail', '')}"
        except (AttributeError, KeyError, RecursionError, TypeError, ValueError):
            shown = text
        print(shown.encode("utf-8", "backslashreplace").decode("utf-8"))


def require(condition, message):
    if not condition:
        raise CheckFailed(message)


def unique_object(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "The test results are malformed (repeated key).")
    return result


def finite_number(text):
    """Reject NaN and Infinity, which Python accepts but JSON does not have, and numbers too large to store."""
    if not math.isfinite(float(text)):
        raise ValueError(f"{text} is not a finite number")
    return float(text)


def is_name(value):
    return isinstance(value, str) and value != ""


def check_results(output, version=None):
    """Return the test files that ran, or fail unless every planned test passed.

    "terraform test" exits with 0 and reports "pass" even when it finds no tests,
    so the plan, the completed tests and the summary must all agree.
    """
    try:
        messages = [json.loads(line.decode("utf-8"), object_pairs_hook=unique_object, parse_constant=finite_number,
                               parse_float=finite_number) for line in output.splitlines()]
    except (RecursionError, ValueError) as error:
        raise CheckFailed(f"The test results are malformed ({type(error).__name__}).") from error
    require(all(isinstance(message, dict) and is_name(message.get("type")) for message in messages),
            "The test results are malformed (unexpected message).")

    def find(kind, key=None):
        return [message.get(key or kind) for message in messages if message["type"] == kind]

    versions, plans, summaries = find("version", "terraform"), find("test_abstract"), find("test_summary")
    require(len(versions) == 1 and is_name(versions[0]) and version in (None, versions[0]),
            f"The results are not from Terraform {version or 'alone'}.")
    require(len(plans) == 1 and len(summaries) == 1, "The test plan or summary is missing or repeated.")

    plan, summary = plans[0], summaries[0]
    require(isinstance(plan, dict) and all(is_name(path) for path in plan), "The test plan is malformed.")
    # Terraform writes null for a test file without run blocks.
    require(all(runs is None or isinstance(runs, list) and all(map(is_name, runs)) for runs in plan.values()),
            "The test plan is malformed.")
    require(plan and all(plan.values()), "No tests ran, or a test file has no run blocks.")
    planned = [(path, run) for path, runs in plan.items() for run in runs]
    require(len(set(planned)) == len(planned), "The test plan repeats a test.")

    for kind, keys, expected in (("test_run", ("path", "run"), planned), ("test_file", ("path",), [(p,) for p in plan])):
        completed = []
        for item in find(kind):
            require(isinstance(item, dict) and all(is_name(item.get(key)) for key in keys)
                    and item.get("progress") in PROGRESS[kind] and type(item.get("elapsed", 0)) is int
                    # Only a completed result has a status.
                    and ("status" in item) == (item["progress"] == "complete"), f"A {kind} result is malformed.")
            name = tuple(item[key] for key in keys)
            require(name in expected, f"A {kind} result is not in the test plan.")
            if item["progress"] == "complete":
                require(item.get("status") == "pass", f"A {kind} result is not a pass.")
                completed.append(name)
        require(sorted(completed) == sorted(expected), f"A planned {kind} is incomplete or repeated.")

    counts = {"passed": len(planned), "failed": 0, "errored": 0, "skipped": 0}
    # In Python, True == 1 and 1.0 == 1, so compare the types as well.
    require(isinstance(summary, dict) and all(type(summary.get(key)) is int and summary[key] >= 0 for key in counts),
            "The test summary is malformed.")
    require(summary.get("status") == "pass" and all(summary[key] == count for key, count in counts.items()),
            "The summary does not match the completed tests.")
    return sorted(plan)


def check_stack(folder, terraform, version, env):
    """Initialize, validate and test one stack. Return its test files."""
    def run(*command, **options):
        sys.stdout.flush()
        result = subprocess.run([terraform, *command], cwd=folder, env=env, **options)
        if "stdout" in options:
            print_results(result.stdout)
        if result.returncode:
            # Report a signal the way a shell does.
            status = result.returncode if result.returncode > 0 else 128 - result.returncode
            raise CheckFailed(f"terraform {command[0]} failed with exit status {status}.", status)
        return result.stdout

    lock = folder / LOCK_FILE
    if not lock.is_file():
        raise CheckFailed("There is no dependency lock file.")
    before = lock.read_bytes()
    run("init", "-backend=false", "-lockfile=readonly", "-input=false")
    run("validate")
    # Bytes, because invalid text must not hide the exit status.
    tests = check_results(run("test", "-json", stdout=subprocess.PIPE), version)
    if lock.read_bytes() != before:
        raise CheckFailed("The dependency lock file changed.")
    return tests


def check_all(root, files, terraform="terraform", version=None, scratch=None, cache=None):
    """Check every stack among files, which are paths relative to root."""
    stacks = find_stacks(files)
    if not stacks:
        raise CheckFailed("No Terraform stack was found.")
    executed = set()
    # Keep the folder name short. Providers create sockets there, and Linux limits their path length.
    with tempfile.TemporaryDirectory(prefix="tf-", dir=scratch or local_scratch()) as work, cache_lock(cache):
        target = Path(work, "code")
        copy_stacks(root, files, stacks, target)
        env = make_environment(Path(work), cache)
        for stack in stacks:
            print(f"== {stack}")
            try:
                tests = check_stack(target / stack, terraform, version, env)
            except CheckFailed as error:
                raise CheckFailed(f"{stack}: {error}", error.status) from error
            executed.update(str(PurePosixPath(stack, test)) for test in tests)
    # Terraform ignores test files in other directories without a warning.
    ignored = sorted({name for name in files if name.endswith(TESTS)} - executed)
    if ignored:
        raise CheckFailed(f"Terraform did not run these test files: {', '.join(ignored)}")


def main():
    parser = argparse.ArgumentParser(description="Validate and test every Terraform stack without AWS access.")
    parser.add_argument("--terraform", default="terraform", help="Terraform executable")
    parser.add_argument("--expect-version", help="fail unless this Terraform version ran the tests")
    parser.add_argument("--github-runner", action="store_true",
                        help="in GitHub Actions, use the runner's temporary folder and no provider cache")
    options = parser.parse_args()
    terraform = shutil.which(options.terraform)
    if not terraform:
        parser.error(f"{options.terraform} was not found")
    # Text that the terminal cannot show must not replace the exit status.
    sys.stdout.reconfigure(errors="backslashreplace")
    try:
        scratch, cache = (runner_scratch(), None) if options.github_runner else (local_scratch(), shared_cache())
        tracked, untracked = list_files(ROOT), untracked_files(ROOT)
        files = tracked + untracked
        new = [name for name in untracked if is_input(name, find_stacks(files)) or name.endswith(TESTS)]
        for name in new:
            print(f"::warning::{name} is not tracked by Git yet. This run includes it, but CI will not.")
        check_all(ROOT, files, os.path.abspath(terraform), options.expect_version, scratch, cache)
    except CheckFailed as error:
        print(f"::error::{error}")
        return error.status
    print("Every Terraform stack passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
