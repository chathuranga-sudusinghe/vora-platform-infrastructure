# Copyright 2026 Chathuranga Sudusinghe
# SPDX-License-Identifier: Apache-2.0
"""Regression tests for the commands in the bootstrap runbook.

The tests run the command blocks of ../../README.md, so the guide stays the only
copy of the commands. aws and terraform are replaced by fake_cli.py, and every
state file and account ID is synthetic. Working files go to the ignored tmp/
folder of the repository and are removed afterwards.

Run from the repository root:
    python3 -I infra/terraform/bootstrap/tests/runbook/test_runbook.py
"""
import hashlib
import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TMP = HERE.parents[4] / "tmp"
GUIDE = (HERE.parents[1] / "README.md").read_text(encoding="utf-8")

KEY = "platform/shared/bootstrap/terraform.tfstate"
LOCK = KEY + ".tflock"
ACCOUNT = "123456789012"


def command_blocks():
    blocks = []
    for indent, body in re.findall(r"^( *)```bash\n(.*?)^\1```", GUIDE, re.S | re.M):
        blocks.append(re.sub(rf"(?m)^{indent}", "", body))
    return blocks


def block(text):
    """Return the only command block that contains text."""
    found = [item for item in command_blocks() if text in item]
    if len(found) != 1:
        raise LookupError(f"{len(found)} runbook blocks contain {text!r}, expected 1")
    return found[0]


CHECK_COMMANDS = block("state_checks.py\" <<'EOF'")
KEYS_UNUSED = block('stop "state key check"')
PROTECT = block("chmod 400")
MIGRATE = block('stop "migration"')
VERIFY_REMOTE = block('stop "remote state verification"')
VERIFY_VERSION = block('stop "version recovery"')
RECONNECT = block('stop "reconnect"')
REBUILD = block('stop "local rebuild"')
COPIED = block('stop "copied state"')
DRILL_FOLDER = block('stop "drill folder"')
DRILL_INIT = block('stop "drill backend"')
DRILL_FIRST = block('stop "first drill version"')
DRILL_SECOND = block('stop "second drill version"')
DRILL_RESTORE = block('stop "drill restore"')
DRILL_AFTER = block('stop "bootstrap state after drill"')

APPLY = "terraform apply"
MIGRATION = "terraform init -lockfile=readonly -migrate-state"


def state(serial="4", lineage="L", resources='[{"v":1}]', outputs="{}"):
    return f'{{"lineage":"{lineage}","serial":{serial},"outputs":{outputs},"resources":{resources}}}'


def version(key, name, latest=True, body="", marker=False):
    return {"Key": key, "VersionId": name, "IsLatest": latest, "body": body, "marker": marker}


CURRENT = version(KEY, "v1", body=state())
DELETED = [version(KEY, "v1", latest=False, body=state()), version(KEY, "m1", marker=True)]
LOCK_HELD = [version(LOCK, "l1")]
LOCK_RELEASED = [version(LOCK, "l1", latest=False), version(LOCK, "l2", marker=True)]


class RunbookTest(unittest.TestCase):
    def run_commands(self, script, objects=(), recovery=None, local=None, checksum=None, **environment):
        """Run script as the runbook does, in a new synthetic checkout."""
        TMP.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="runbook-", dir=TMP) as folder:
            root = Path(folder)
            programs, private, checkout = root / "bin", root / "recovery", root / "checkout"
            for path in (programs, private, checkout):
                path.mkdir()
            for name in ("aws", "terraform"):
                (programs / name).symlink_to(HERE / "fake_cli.py")

            copy = private / "pre-migration.tfstate"
            copy.write_text(recovery or state(), encoding="utf-8")
            digest = checksum or hashlib.sha256(copy.read_bytes()).hexdigest()
            (private / "pre-migration.sha256").write_text(f"{digest}  {copy}\n", encoding="utf-8")

            (checkout / "backend.tf").write_text("local", encoding="utf-8")
            (checkout / "backend.tf.example").write_text("s3", encoding="utf-8")
            (checkout / "backend.tfbackend").write_text(
                f'bucket = "B"\nkey = "{KEY}"\nregion = "ap-south-1"\nencrypt = true\n'
                f'use_lockfile = true\nallowed_account_ids = ["{ACCOUNT}"]\n', encoding="utf-8")
            if local:
                (checkout / "terraform.tfstate").write_text(local, encoding="utf-8")

            store, log = root / "store.json", root / "calls.log"
            store.write_text(json.dumps(list(objects)), encoding="utf-8")
            log.touch()
            result = subprocess.run(
                ["bash", "-c", f'{CHECK_COMMANDS}. "$RECOVERY_DIR/state_checks.sh"\n{script}'],
                cwd=checkout, capture_output=True, text=True, timeout=60, check=False,
                env={
                    "PATH": f"{programs}:/usr/bin:/bin", "HOME": folder,
                    "FAKE_STORE": str(store), "FAKE_LOG": str(log),
                    "RECOVERY_DIR": str(private), "ACCOUNT_ID": ACCOUNT, "BUCKET": "B",
                    "REGION": "ap-south-1", "KEY": KEY, **environment,
                })
            self.assertNotIn("fake_cli: unsupported", result.stderr)
            return result.returncode, result.stdout + result.stderr, log.read_text(encoding="utf-8")

    def assert_passes(self, script, expected, calls=(), never=(), **setup):
        code, output, log = self.run_commands(script, **setup)
        self.assertEqual(code, 0, output)
        self.assertNotIn("STOP", output)
        self.check(output, log, expected, calls, never)

    def assert_stops(self, script, expected, calls=(), never=(), **setup):
        code, output, log = self.run_commands(script, **setup)
        self.assertNotEqual(code, 0, output)
        self.check(output, log, expected, calls, never)

    def check(self, output, log, expected, calls, never):
        self.assertIn(expected, output)
        for text in calls:
            self.assertIn(text, log)
        for text in never:
            self.assertNotIn(text, output + log)


class StateComparison(RunbookTest):
    COMPARE = 'compare_state "$RECOVERY_DIR/pre-migration.tfstate" terraform.tfstate'

    def test_accepts_equivalent_state(self):
        cases = {
            "identical": (state(), state()),
            "higher serial": (state(), state("5")),
            "zero serial": (state("0"), state("0")),
            "largest serial": (state(), state(str(2**64 - 1))),
        }
        for name, (recovery, local) in cases.items():
            with self.subTest(name):
                self.assert_passes(self.COMPARE, "\nmatch\n", recovery=recovery, local=local)

    def test_reports_different_state(self):
        cases = {
            "lower serial": (state(), state("3")),
            "lineage": (state(), state(lineage="M")),
            "resource": (state(), state("6", resources='[{"v":2}]')),
            "decimal precision": (state(resources='[{"v":0.1}]'), state(resources='[{"v":0.10000000000000000001}]')),
            "large number precision": (
                state(resources='[{"v":9007199254740993.0}]'), state(resources='[{"v":9007199254740992.0}]')),
            "true and 1": (state(resources='[{"v":true}]'), state(resources='[{"v":1}]')),
            "false and 0": (state(outputs='{"a":false}'), state(outputs='{"a":0}')),
        }
        for name, (recovery, local) in cases.items():
            with self.subTest(name):
                self.assert_stops(self.COMPARE, "mismatch", recovery=recovery, local=local)

    def test_rejects_invalid_state(self):
        serials = ("true", "4.5", "5.0", "5e0", '"5"', "-1", "null", str(2**64))
        cases = {f"serial {serial}": (state(), state(serial)) for serial in serials}
        cases["fractional serial in recovery copy"] = (state("4.5"), state("5"))
        cases["duplicate field"] = (state(), state()[:-1] + ',"serial":9}')
        cases["no resources"] = (state(resources="[]"), state(resources="[]"))
        for name, (recovery, local) in cases.items():
            with self.subTest(name):
                self.assert_stops(self.COMPARE, "unresolved", recovery=recovery, local=local)

    def test_never_prints_state_contents(self):
        self.assert_stops(self.COMPARE, "unresolved", never=("PRIVATE", "Traceback"), local='{"PRIVATE')
        self.assert_stops(
            self.COMPARE, "mismatch", never=("PRIVATE",),
            recovery=state(resources='[{"v":"PRIVATE-A"}]'), local=state(resources='[{"v":"PRIVATE-B"}]'))


class BackendMetadata(RunbookTest):
    def edited(self, change):
        return (
            "terraform init -backend-config=backend.tfbackend\npython3 -I - <<'PY'\nimport json\n"
            "path = '.terraform/terraform.tfstate'\nwith open(path) as file:\n    data = json.load(file)\n"
            f"backend = data['backend']\ntext = None\n{change}\n"
            "with open(path, 'w') as file:\n    file.write(text or json.dumps(data))\nPY\n"
            'check_backend "$KEY"')

    def test_accepts_supported_format(self):
        self.assert_passes(self.edited("pass"), "backend: match")

    def test_rejects_unsupported_versions(self):
        changes = ["del data['version']"]
        changes += [f"data['version'] = {value}" for value in ("99", "2", "0", "None", "'3'", "True", "3.0")]
        for change in changes:
            with self.subTest(change):
                self.assert_stops(self.edited(change), "unsupported metadata version", never=("backend: match",))

    def test_rejects_unexpected_structure(self):
        for change in (
            "data['state_store'] = {}", "del data['terraform_version']", "del data['backend']",
            "data['backend'] = None", "data['backend'] = []", "backend['extra'] = None", "del backend['hash']",
            "backend['hash'] = '1'", "backend['config'] = []", "data = []",
            "text = '{\"version\": 99, ' + json.dumps(data)[1:]",
        ):
            with self.subTest(change):
                self.assert_stops(self.edited(change), "unresolved", never=("backend: match",))

    def test_rejects_other_settings(self):
        self.assert_stops(
            self.edited("backend['config']['skip_credentials_validation'] = True"),
            "mismatch skip_credentials_validation")
        self.assert_stops(self.edited("backend['type'] = 'local'"), "backend: mismatch")


class KeyStatus(RunbookTest):
    STATUS = 'key_state "$KEY"'

    def test_reports_status(self):
        self.assert_passes(self.STATUS, "unused")
        self.assert_passes(self.STATUS, "unused", objects=LOCK_HELD)
        self.assert_passes(self.STATUS, "current v1", objects=[CURRENT])
        self.assert_passes(self.STATUS, "released", objects=DELETED)

    def test_unclear_listing_is_unresolved(self):
        marker = version(KEY, "m0", latest=False, marker=True)
        self.assert_stops(self.STATUS, "unresolved", objects=[marker, CURRENT])
        self.assert_stops(self.STATUS, "unresolved", FAKE_LIST_FAILS="1")
        self.assert_stops(self.STATUS, "unresolved", FAKE_NEXT_TOKEN="t")
        self.assert_stops(self.STATUS, "unresolved", BUCKET="", never=("aws ",))

    def test_step_3_requires_unused_keys(self):
        self.assert_passes(KEYS_UNUSED, "keys are unused")
        self.assert_stops(KEYS_UNUSED, "STOP", objects=DELETED, never=("keys are unused",))
        self.assert_stops(KEYS_UNUSED, "STOP", FAKE_LIST_FAILS="1", never=("keys are unused",))
        self.assert_stops('current_version "$KEY"', "", objects=DELETED)


class RecoveryCopyAndMigration(RunbookTest):
    def test_protects_new_copy(self):
        self.assert_passes(
            'rm "$RECOVERY_DIR"/pre-migration.*\n' + PROTECT + 'stat -c "mode %a" "$RECOVERY_DIR/pre-migration.tfstate"',
            "mode 400", local=state())

    def test_never_replaces_existing_copy(self):
        self.assert_stops(PROTECT, "STOP: recovery copy", local=state("9"), never=("match",))

    def test_migrates_when_every_check_passes(self):
        self.assert_passes(MIGRATE, "backend: match", local=state(), calls=(MIGRATION,))
        self.assert_passes(MIGRATE, "backend: match", local=state(), objects=LOCK_RELEASED, calls=(MIGRATION,))

    def test_failed_check_blocks_migration(self):
        cases = {
            "checksum": {"checksum": "0" * 64},
            "workspace": {"FAKE_WORKSPACE": "dev"},
            "key in use": {"objects": [CURRENT]},
            "delete marker": {"objects": DELETED},
            "lock held": {"objects": LOCK_HELD},
            "listing failure": {"FAKE_LIST_FAILS": "1"},
        }
        for name, setup in cases.items():
            with self.subTest(name):
                self.assert_stops(MIGRATE, "STOP: migration", local=state(), never=("-migrate-state",), **setup)


class RemoteState(RunbookTest):
    CONNECTED = "terraform init -backend-config=backend.tfbackend\n" + VERIFY_REMOTE

    def test_verifies_matching_state(self):
        self.assert_passes(self.CONNECTED, "verified version: v1", objects=[CURRENT])
        self.assert_passes("STATE_VERSION=v1\n" + VERIFY_VERSION, "match", objects=[CURRENT])

    def test_reports_different_state(self):
        changed = version(KEY, "v1", body=state("5", resources='[{"v":2}]'))
        self.assert_stops(self.CONNECTED, "mismatch", objects=[changed], never=("verified version",))

    def test_failed_check_prevents_comparison(self):
        never = ("lineage:", "verified version")
        self.assert_stops(self.CONNECTED, "STOP", objects=[CURRENT], never=never, FAKE_PULL_FAILS="1")
        self.assert_stops(self.CONNECTED, "STOP", objects=[CURRENT], never=never, checksum="0" * 64)
        self.assert_stops(
            self.CONNECTED, "backend: mismatch key", objects=[CURRENT], never=never, FAKE_EFFECTIVE_KEY="other")
        self.assert_stops(
            'echo old > "$RECOVERY_DIR/remote.tfstate"\n' + self.CONNECTED, "STOP", objects=[CURRENT], never=never)
        self.assert_stops(
            "STATE_VERSION=v1\n" + VERIFY_VERSION, "STOP", objects=[CURRENT], never=never, FAKE_GET_FAILS="1")
        self.assert_stops(
            "STATE_VERSION=\n" + VERIFY_VERSION, "STOP", objects=[CURRENT], never=("get-object",))


class InterruptedMigration(RunbookTest):
    def test_rebuilds_local_checkout(self):
        self.assert_passes(REBUILD, "match", calls=("terraform init", "terraform plan"))

    def test_rebuild_preconditions(self):
        never = ("terraform init",)
        self.assert_stops(REBUILD, "STOP: local rebuild", local=state(), never=never)
        self.assert_stops(REBUILD, "STOP: local rebuild", checksum="0" * 64, never=never)
        self.assert_stops(REBUILD, "STOP: local rebuild", FAKE_PLAN_EXIT="2")

    def test_copied_state(self):
        self.assert_passes(COPIED, "match", objects=[CURRENT], never=("terraform init",))
        changed = version(KEY, "v1", body=state(lineage="M"))
        self.assert_stops(COPIED, "mismatch", objects=[changed])
        self.assert_stops(COPIED, "STOP: copied state", objects=DELETED, never=("get-object",))

    def test_reconnects_without_migration(self):
        self.assert_passes(RECONNECT, "aws_s3_bucket", objects=[CURRENT], never=("-migrate-state",))
        self.assert_stops(
            RECONNECT, "STOP: reconnect", objects=[CURRENT], never=("aws_s3_bucket",), FAKE_EFFECTIVE_KEY="other")


class RestoreDrill(RunbookTest):
    START = DRILL_FOLDER + DRILL_INIT
    WRITES = (APPLY, "copy-object")

    def test_complete_drill(self):
        self.assert_passes(
            self.START + DRILL_FIRST + DRILL_SECOND + DRILL_RESTORE + DRILL_AFTER, "bootstrap state unchanged",
            objects=[CURRENT], calls=(APPLY + " revision=one", APPLY + " revision=two"), never=("copy-object " + KEY,))

    def test_every_attempt_is_new(self):
        self.assert_passes(
            DRILL_FOLDER + "cd ../.. && rm -r tmp\nfirst=$DRILL_KEY\n" + DRILL_FOLDER
            + '[ "$first" != "$DRILL_KEY" ] && echo "keys differ"', "keys differ")
        self.assert_stops(DRILL_FOLDER + "cd ../..\n" + DRILL_FOLDER + "false", "STOP: drill folder")

    def test_environment_override_blocks_init(self):
        for name in ("TF_WORKSPACE", "TF_DATA_DIR", "TF_CLI_ARGS", "TF_CLI_ARGS_init"):
            with self.subTest(name):
                never = ("terraform init",)
                self.assert_stops(self.START, "STOP: drill backend", never=never, **{name: "x"})
                self.assert_stops(RECONNECT, "STOP: reconnect", objects=[CURRENT], never=never, **{name: "x"})

    def test_failed_check_blocks_every_write(self):
        cases = {
            "bootstrap key in use": ("", {"FAKE_EFFECTIVE_KEY": KEY}),
            "workspace": ("", {"FAKE_WORKSPACE": "dev"}),
            "listing failure": ("", {"FAKE_LIST_FAILS": "1"}),
            "truncated listing": ("", {"FAKE_NEXT_TOKEN": "t"}),
            "drill key is bootstrap key": ("DRILL_KEY=$KEY\n", {}),
            "empty drill key": ("DRILL_KEY=\n", {}),
            "unknown metadata version": (
                "sed -i 's/\"version\": 3/\"version\": 99/' .terraform/terraform.tfstate\n", {}),
        }
        for suffix in ("", ".tflock"):
            for marker in (False, True):
                entry = json.dumps(version("DRILL", "x", marker=marker)).replace("DRILL", f"'\"$DRILL_KEY\"'{suffix}")
                cases[f"used key {suffix or 'state'}, marker {marker}"] = (
                    f"""printf '[%s]' '{entry}' > "$FAKE_STORE.used"\n"""
                    'python3 -I -c "import json,sys; a,b=sys.argv[1:]; s=json.load(open(a))+json.load(open(b)); '
                    'json.dump(s,open(a,\'w\'))" "$FAKE_STORE" "$FAKE_STORE.used"\n', {})
        for name, (change, environment) in cases.items():
            with self.subTest(name):
                self.assert_stops(
                    self.START + change + DRILL_FIRST + DRILL_SECOND + DRILL_RESTORE, "STOP: first drill version",
                    objects=[CURRENT], never=self.WRITES, **environment)

    def test_detects_wrong_result(self):
        steps = self.START + DRILL_FIRST + DRILL_SECOND + DRILL_RESTORE
        self.assert_stops(
            steps, "STOP: drill restore", objects=[CURRENT], never=("drill restore passed",), FAKE_OUTPUT="two")
        self.assert_stops(
            steps + "sed -i 's/\"v1\"/\"v9\"/' \"$FAKE_STORE\"\n" + DRILL_AFTER,
            "STOP: bootstrap state after drill", objects=[CURRENT], never=("bootstrap state unchanged",))


if __name__ == "__main__":
    unittest.main()
