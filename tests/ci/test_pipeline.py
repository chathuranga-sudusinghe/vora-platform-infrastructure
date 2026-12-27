# Copyright 2026 Chathuranga Sudusinghe
# SPDX-License-Identifier: Apache-2.0
"""Regression tests for the release and drift workflows and their script.

test_ci.py loads these tests, so CI runs them without another step. The tests use
stand-ins for aws and terraform. They never contact AWS or GitHub.

Run from the repository root:
    python3 -I tests/ci/test_ci.py
"""
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


checks = load("terraform_checks", "tests/ci/terraform_checks.py")
pipeline = load("pipeline", "infra/terraform/pipeline.py")

ACCOUNT, EMAIL = "123456789012", "owner@example.com"
PLAN = b"synthetic plan"
SUBSCRIPTION = "arn:aws:sns:ap-south-1:123456789012:vora-platform-alerts:1a2b"
# S3 version IDs can contain these characters.
VERSION, TEXT_VERSION = "-3sL4kqt/JlcpXroDTDmJ+rmSpX=\u00e9", "text.version_2+/"
DIGEST = hashlib.sha256(PLAN).hexdigest()
CODE = f"{DIGEST[:8]}-1"
KEY = "platform/shared/platform/plans/7-1/plan.tfplan"
SECRET = "SENSITIVE-OUTPUT arn:aws:sts::123456789012:assumed-role/vora-platform-plan/x"


def change(address, *actions):
    return {"address": address, "change": {"actions": list(actions)}}


class Commands(unittest.TestCase):
    """The script with a synthetic AWS account and Terraform."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="p-", dir=checks.local_scratch())
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.calls, self.stored, self.messages = [], {}, []
        self.object = PLAN
        self.plan_status = {"audit": 2, "platform": 2}
        self.changes = [change("aws_ssm_parameter.release", "update")]
        self.text = f"{SECRET} full plan"
        self.failing = {}
        self.trail = {"IsLogging": True, "LatestDeliveryTime": pipeline.time.time() - 60}
        self.pending = "false"
        self.topic = {"SubscriptionsConfirmed": "1", "SubscriptionsPending": "0"}
        self.subscription = change("aws_sns_topic_subscription.owner", "no-op")
        self.subscription["change"]["after"] = {"arn": SUBSCRIPTION}
        self.state = [{"Key": "platform/shared/platform/terraform.tfstate"}]
        self.record = "v1.2.3"
        environment = {
            "PATH": os.environ["PATH"], "RUNNER_TEMP": str(self.folder), "GITHUB_OUTPUT": str(self.folder / "output"),
            "GITHUB_STEP_SUMMARY": str(self.folder / "summary"), "GITHUB_RUN_ID": "7", "GITHUB_RUN_ATTEMPT": "1",
            "GITHUB_SERVER_URL": "https://github.example", "GITHUB_REPOSITORY": "o/r", "AWS_ACCOUNT_ID": ACCOUNT,
            "ALERT_EMAIL": EMAIL, "RELEASE": "v1.2.3", "PLAN_KEY": KEY, "PLAN_VERSION": VERSION, "PLAN_DIGEST": DIGEST,
        }
        for patch in (mock.patch.dict(os.environ, environment, clear=True),
                      mock.patch.object(pipeline.subprocess, "run", self.fake),
                      mock.patch.object(pipeline.time, "sleep", self.sleep),
                      mock.patch.object(pipeline.time, "monotonic", lambda: self.clock)):
            patch.start()
            self.addCleanup(patch.stop)
        self.clock = 0

    def sleep(self, seconds):
        self.clock += seconds

    def fake(self, command, **options):
        """Stand in for aws, terraform and git."""
        name = " ".join(command[:3] if command[0] == "aws" else command[:2])
        self.calls.append(list(command))
        if name in self.failing:
            return subprocess.CompletedProcess(command, 1, SECRET, self.failing[name])
        status, result = 0, SECRET
        if command[0] == "aws":
            result = json.dumps(self.aws(command) or {})
        elif name == "terraform plan":
            status = self.plan_status[Path(options["cwd"]).name]
            Path(command[-1].removeprefix("-out=")).write_bytes(PLAN)
        elif name == "terraform show" and "-json" in command:
            result = json.dumps({"resource_changes": self.changes + [self.subscription], "variables": {"alert_email": {"value": EMAIL}}})
        elif command[0] == "git":
            status, result = getattr(self, "git", (0, ""))
        elif name == "terraform show":
            result = self.text
        return subprocess.CompletedProcess(command, status, result, "")

    def aws(self, command):
        value = lambda option: command[command.index(option) + 1]
        operation = command[2]
        if operation == "put-object":
            self.stored[value("--key")] = Path(value("--body")).read_bytes()
            return {"VersionId": TEXT_VERSION if value("--key").endswith(".txt") else VERSION}
        if operation == "get-object":
            Path(command[-1]).write_bytes(self.object)
        if operation == "publish":
            self.messages.append((value("--subject"), value("--message")))
        if operation == "get-trail-status":
            return self.trail
        if operation == "get-subscription-attributes":
            self.assertEqual(value("--subscription-arn"), SUBSCRIPTION)
            return {"Attributes": {"PendingConfirmation": self.pending}}
        if operation == "get-topic-attributes":
            self.assertEqual(value("--topic-arn"), SUBSCRIPTION.rsplit(":", 1)[0])
            return {"Attributes": self.topic}
        if operation == "list-objects-v2":
            self.assertEqual(value("--prefix"), "platform/shared/platform/terraform.tfstate")
            return {"Contents": self.state} if self.state else {}
        if operation == "get-parameter":
            return {"Parameter": {"Value": self.record}}
        return {}

    def main(self, *arguments):
        """Run a command. Return its status and everything that is public."""
        public = io.StringIO()
        with mock.patch.object(pipeline.sys, "argv", ["pipeline.py", *arguments]), contextlib.redirect_stdout(public):
            status = pipeline.main()
        files = [self.folder / name for name in ("output", "summary")]
        text = public.getvalue() + "".join(file.read_text() for file in files if file.exists())
        for private in (ACCOUNT, EMAIL, "SENSITIVE", "arn:aws", "aws_ssm_parameter", "aws_sns"):
            self.assertNotIn(private, text)
        return status, text

    def outputs(self):
        return dict(line.split("=", 1) for line in (self.folder / "output").read_text().splitlines())

    def ran(self, *start):
        return [call for call in self.calls if call[:len(start)] == list(start)]

    def test_plan_is_stored_privately_and_identified(self):
        self.changes += [change("aws_a.new", "create"), change("aws_b.replaced", "delete", "create"),
                         change("aws_c.same", "no-op"), change("data.aws_d.read", "read")]
        status, public = self.main("plan", "platform")
        self.assertEqual(status, 0, public)
        self.assertEqual(self.outputs(), {"changed": "true", "key": KEY, "version": VERSION, "digest": DIGEST, "code": CODE})
        self.assertEqual(self.stored[KEY], PLAN)
        self.assertIn("2 to add, 1 to change, 1 to destroy", public)
        self.assertIn(DIGEST, public)
        subject, message = self.messages[0]
        self.assertEqual(subject, f"VORA: Approve plan {CODE}? platform v1.2.3")
        self.assertIn(f"Plan code: `{CODE}`", public)
        # The message holds the exact text that belongs to this plan.
        self.assertIn(self.text, message)
        self.assertIn(f"only if the waiting job shows the plan code {CODE}.", message)
        text = KEY.replace("plan.tfplan", "plan.txt")
        self.assertIn(f"`{text}`, version `{TEXT_VERSION}`", public)
        for expected in (text, f"version {TEXT_VERSION}, in the bucket", DIGEST, "update: aws_ssm_parameter.release", "https://github.example/o/r/actions/runs/7"):
            self.assertIn(expected, message)
        self.assertNotIn("aws_c.same", message)

    def test_long_message_is_replaced_by_a_short_one(self):
        """The limit covers the text, the list of changes and the link together."""
        several = [change(f"aws_ssm_parameter.item_{number}", "update") for number in range(1500)]
        for name, text, changes in (("text", "\u00e9" * (pipeline.MESSAGE_SIZE // 2 + 1), self.changes),
                                    ("together", "x" * (pipeline.MESSAGE_SIZE - 1000), several)):
            with self.subTest(name), mock.patch.multiple(self, text=text, changes=changes):
                self.messages.clear()
                self.assertEqual(self.main("plan", "platform")[0], 0)
                [(subject, message)] = self.messages
                self.assertLess(len(message.encode()), 2000)
                self.assertIn(CODE, subject)
                for expected in ("too long to send", f"plan code {CODE}.", f"version {TEXT_VERSION}, in the bucket", "/actions/runs/7"):
                    self.assertIn(expected, message)
                self.assertEqual(self.stored[KEY.replace("plan.tfplan", "plan.txt")].decode(), text)
        self.changes = several * 3
        self.drift()
        self.assertIn("private logs", self.messages[0][1])
        self.assertLess(len(self.messages[0][1].encode()), 2000)

    def test_message_that_cannot_start_does_not_stop_the_release(self):
        run = self.fake

        def refuse(command, **options):
            if command[1] == "sns":
                raise OSError(7, SECRET)
            return run(command, **options)
        with mock.patch.object(pipeline.subprocess, "run", refuse):
            status, public = self.main("plan", "platform")
        self.assertEqual(status, 0)
        self.assertIn("::warning::Delivery of the message is not confirmed. The command could not start.", public)

    def test_message_that_hangs_does_not_stop_the_release(self):
        run = self.fake
        for operation in ("get-topic-attributes", "publish"):
            def hang(command, **options):
                if command[2] == operation:
                    self.assertLessEqual(options["timeout"] or 1e9, 120, "The job needs its time for the plan")
                    raise subprocess.TimeoutExpired([SECRET], options["timeout"])
                return run(command, **options)
            with self.subTest(operation), mock.patch.object(pipeline.subprocess, "run", hang):
                status, public = self.main("plan", "platform")
                self.assertEqual(status, 0, public)
                self.assertIn(
                    f"::warning::Delivery of the message is not confirmed. aws sns {operation} took longer than", public)
                self.assertEqual(self.outputs()["code"], CODE)

    def test_another_attempt_has_another_code(self):
        """Even the same plan gets a new code, so equal digests cannot confuse two attempts."""
        self.main("plan", "platform")
        with mock.patch.dict(os.environ, {"GITHUB_RUN_ATTEMPT": "2"}):
            self.main("plan", "platform")
        self.assertEqual(self.outputs()["code"], f"{DIGEST[:8]}-2")
        self.assertNotIn(CODE, "".join(self.messages[1]))

    def test_plan_uses_the_state_of_its_own_stack_and_the_locked_provider(self):
        self.main("plan", "audit")
        start = self.ran("terraform", "init")[0]
        self.assertIn("-lockfile=readonly", start)
        for expected in ("key=platform/shared/audit/terraform.tfstate", "use_lockfile=true", "encrypt=true",
                         f'allowed_account_ids=["{ACCOUNT}"]', f"bucket=vora-terraform-state-{ACCOUNT}-ap-south-1-an"):
            self.assertIn(f"-backend-config={expected}", start)
        self.assertFalse(self.ran("terraform", "apply"))

    def test_plan_without_changes_needs_no_approval(self):
        self.plan_status["audit"] = 0
        self.assertEqual(self.main("plan", "audit")[0], 0)
        self.assertEqual(self.outputs(), {"changed": "false"})
        self.assertFalse(self.messages)

    def test_plan_requires_an_object_version(self):
        for version in ({}, {"VersionId": "null"}, {"VersionId": "a\nchanged=false"}, {"VersionId": "a" * 1025},
                        {"VersionId": "\u00e9" * 513}):
            with self.subTest(version), mock.patch.object(self, "aws", lambda command: version):
                self.assertEqual(self.main("plan", "platform")[0], 1)
                self.assertFalse((self.folder / "output").exists())

    def test_failures_stay_private(self):
        """The error of AWS names the account and role. Only its code is public."""
        error = f"An error occurred (AccessDenied) when calling the PutObject operation: {SECRET}"
        for name, command, reason in (("terraform plan", "plan", "terraform plan failed with exit status 1"),
                                      ("aws s3api put-object", "plan", "(AccessDenied)"),
                                      ("aws s3api get-object", "apply", "(AccessDenied)"),
                                      ("terraform apply", "apply", "terraform apply failed")):
            with self.subTest(name):
                self.failing = {name: error}
                status, public = self.main(command, "platform")
                self.assertEqual(status, 1)
                self.assertIn(reason, public)
                if name.startswith("terraform"):
                    self.assertIn(SECRET.encode(), self.stored[f"platform/shared/platform/logs/7-1-{command}.txt"])

    def test_values_of_the_plan_are_not_logged(self):
        self.main("plan", "audit")
        self.assertNotIn(EMAIL.encode(), self.stored["platform/shared/audit/logs/7-1-plan.txt"])

    def test_missing_topic_does_not_stop_the_first_release(self):
        for operation in ("get-topic-attributes", "publish"):
            with self.subTest(operation):
                self.failing = {f"aws sns {operation}": "An error occurred (NotFound) when calling the operation"}
                self.messages.clear()
                status, public = self.main("plan", "audit")
                self.assertEqual(status, 0)
                self.assertIn(
                    f"::warning::Delivery of the message is not confirmed. aws sns {operation} failed", public)
                self.assertEqual(self.messages, [])

    def test_apply_uses_the_approved_version(self):
        status, public = self.main("apply", "platform")
        self.assertEqual(status, 0, public)
        download = self.ran("aws", "s3api", "get-object")[0]
        self.assertEqual(download[download.index("--key") + 1], KEY)
        self.assertIn(f"--version-id={VERSION}", download)
        [command] = self.ran("terraform", "apply")
        self.assertEqual(command[-1], str(self.folder / "platform.tfplan"))
        self.assertFalse(self.ran("terraform", "plan"), "Apply must not create another plan")

    def test_apply_rejects_another_plan(self):
        self.object = b"other plan"
        status, public = self.main("apply", "platform")
        self.assertEqual(status, 1)
        self.assertIn("Nothing was applied", public)
        self.assertFalse(self.ran("terraform"))

    def test_apply_rejects_incomplete_approval(self):
        for name, values in {"PLAN_KEY": ("", KEY.replace("/platform/plans", "/audit/plans"), KEY + "x", "../" + KEY),
                             "PLAN_VERSION": ("", "null", "a\n", "a" * 1025, "\u00e9" * 513), "PLAN_DIGEST": ("", DIGEST[:-1], DIGEST.upper()),
                             "AWS_ACCOUNT_ID": ("", "1")}.items():
            for value in values:
                with self.subTest(name, value=value), mock.patch.dict(os.environ, {name: value}):
                    self.assertEqual(self.main("apply", "platform")[0], 1)
                    self.assertFalse(self.ran("terraform"))

    def test_check_requires_a_matching_stack(self):
        self.assertEqual(self.main("check", "platform")[0], 1)
        self.plan_status = {"audit": 0, "platform": 0}
        self.assertEqual(self.main("check", "platform")[0], 0)
        self.assertEqual(self.main("check", "audit")[0], 0)
        self.record = "v1.2.2"
        self.assertEqual(self.main("check", "platform")[0], 1)

    def test_check_requires_working_audit_and_alerts(self):
        self.plan_status["audit"] = 0
        old = "2020-01-01T00:00:00+00:00"
        for name, trail, pending in (("not logging", self.trail | {"IsLogging": False}, "false"), ("no status", {}, "false"),
                                       ("no delivery", {"IsLogging": True}, "false"),
                                       ("old delivery", self.trail | {"LatestDeliveryTime": old}, "false"),
                                       ("error", self.trail | {"LatestDeliveryError": "AccessDenied"}, "false"),
                                       ("digest error", self.trail | {"LatestDigestDeliveryError": "x"}, "false"),
                                       ("address not confirmed", self.trail, "true"), ("unknown", self.trail, "")):
            with self.subTest(name), mock.patch.multiple(self, trail=trail, pending=pending, create=True):
                self.clock = 0
                self.assertEqual(self.main("check", "audit")[0], 1)
                self.assertGreaterEqual(self.clock, pipeline.WAIT)

    def test_check_requires_the_subscription_of_the_owner(self):
        self.plan_status["audit"] = 0
        self.subscription = change("aws_sns_topic_subscription.other", "no-op")
        self.assertEqual(self.main("check", "audit")[0], 1)

    def test_check_rejects_another_subscriber(self):
        self.plan_status["audit"] = 0
        for confirmed, pending, status in (("1", "0", 0), ("0", "0", 0), ("0", "1", 0), ("2", "0", 1), ("1", "1", 1),
                                           ("10", "0", 1), (None, "0", 1), ("1", None, 1), ("x", "0", 1)):
            with self.subTest(confirmed=confirmed, pending=pending):
                self.clock = 0
                values = {"SubscriptionsConfirmed": confirmed, "SubscriptionsPending": pending}
                self.topic = {name: value for name, value in values.items() if value is not None}
                self.assertEqual(self.main("check", "audit")[0], status)

    def test_check_tries_failed_requests_again_until_the_deadline(self):
        self.plan_status["audit"] = 0
        for request in ("cloudtrail get-trail-status", "sns get-subscription-attributes", "sns get-topic-attributes"):
            error = {f"aws {request}": "An error occurred (InternalError) when calling the operation"}
            with self.subTest(request):
                self.clock, self.failing = 0, dict(error)

                def recover(seconds):
                    self.sleep(seconds)
                    self.failing.clear()
                with mock.patch.object(pipeline.time, "sleep", recover):
                    self.assertEqual(self.main("check", "audit")[0], 0)
                self.assertEqual(self.clock, pipeline.PAUSE)
                self.clock, self.failing = 0, dict(error)
                status, public = self.main("check", "audit")
                self.assertEqual(status, 1)
                self.assertIn("::error::aws " + request, public)
                self.assertGreaterEqual(self.clock, pipeline.WAIT)

    def test_check_limits_the_time_of_a_request(self):
        self.plan_status["audit"] = 0
        run, limits = self.fake, []

        def record(command, **options):
            if command[1] in ("cloudtrail", "sns"):
                limits.append(options["timeout"])
            return run(command, **options)
        with mock.patch.object(pipeline.subprocess, "run", record):
            self.assertEqual(self.main("check", "audit")[0], 0)
        self.assertEqual(limits, [pipeline.REQUEST_TIME] * 3)

    def test_plan_is_not_sent_to_another_subscriber(self):
        for topic, sent in (({"SubscriptionsConfirmed": "1", "SubscriptionsPending": "1"}, 1), ({}, 0)):
            with self.subTest(topic):
                self.messages.clear()
                self.topic = topic
                status, public = self.main("plan", "platform")
                self.assertEqual((status, len(self.messages)), (0, sent), public)
                self.assertEqual(self.outputs()["code"], CODE)
                for _, message in self.messages:
                    self.assertIn("more than one subscription", message)
                    self.assertIn("https://github.example/o/r/actions/runs/7", message)
                    for private in (self.text, "aws_ssm_parameter", ACCOUNT):
                        self.assertNotIn(private, message)

    def test_check_waits_for_the_first_log_file(self):
        self.plan_status["audit"] = 0
        ready, self.trail = self.trail, {"IsLogging": True}
        with mock.patch.object(pipeline.time, "sleep", lambda _: setattr(self, "trail", ready)):
            self.assertEqual(self.main("check", "audit")[0], 0)

    def test_release_must_be_stable_and_on_main(self):
        good = {"PRERELEASE": "false", "GITHUB_REF": "refs/tags/v1.2.3"}
        with mock.patch.dict(os.environ, good):
            self.assertEqual(self.main("verify-release")[0], 0)
            self.assertEqual(self.ran("git"), [["git", "merge-base", "--is-ancestor", "HEAD", "origin/main"]])
            self.git = (1, "")
            self.assertEqual(self.main("verify-release")[0], 1)
        self.git = (0, "")
        for change in ({"PRERELEASE": "true"}, {"PRERELEASE": ""}, {"GITHUB_REF": "refs/heads/dev"},
                       {"RELEASE": "v1.2.3-rc.1", "GITHUB_REF": "refs/tags/v1.2.3-rc.1"},
                       {"RELEASE": "1.2.3", "GITHUB_REF": "refs/tags/1.2.3"},
                       {"RELEASE": "v1.2.3\n", "GITHUB_REF": "refs/tags/v1.2.3\n"},
                       {"RELEASE": "v01.2.3", "GITHUB_REF": "refs/tags/v01.2.3"}, {"RELEASE": ""}):
            with self.subTest(change), mock.patch.dict(os.environ, good | change):
                self.assertEqual(self.main("verify-release")[0], 1)

    def report(self, **changes):
        self.messages.clear()
        results = {name: {"result": "success"} for name in pipeline.JOBS} | {
            name.replace("_", "-"): {"result": result} for name, result in changes.items()}
        with mock.patch.dict(os.environ, {"NEEDS": json.dumps({k: v for k, v in results.items() if v["result"]}, indent=2)}):
            self.assertEqual(self.main("report")[0], 0)
        return self.messages[0][0]

    def test_report_sends_success_and_failure(self):
        self.assertEqual(self.report(), "VORA: v1.2.3 deployed")
        self.assertEqual(self.report(apply_audit="skipped"), "VORA: v1.2.3 deployed")
        for name in pipeline.JOBS:
            for result in ("failure", "cancelled", None) + (() if name.startswith("apply-") else ("skipped",)):
                with self.subTest(name, result=result):
                    self.assertIn("FAILED", self.report(**{name.replace("-", "_"): result}))

    def test_drift_check_waits_for_the_first_release(self):
        for tags, exists in (("", "false"), ("v1.0.0-rc.1\nold\n", "false"), ("v1.0.0-rc.1\nv0.1.0\n", "true")):
            with self.subTest(tags):
                self.git = (0, tags)
                self.assertEqual(self.main("find-release")[0], 0)
                self.assertEqual(self.outputs()["exists"], exists)

    def test_drift_check_uses_the_deployed_release(self):
        self.assertEqual(self.main("read-release")[0], 0)
        self.assertEqual(self.outputs(), {"release": "v1.2.3"})
        for record in ("", "dev", "v1.2.3\nx=y"):
            with self.subTest(record):
                self.record = record
                self.messages.clear()
                self.assertEqual(self.main("read-release")[0], 1)
                self.assertIn("drift check could not run", self.messages[0][0])
        self.failing = {"aws ssm get-parameter": "An error occurred (ParameterNotFound) when calling the GetParameter operation"}
        self.assertEqual(self.main("read-release")[0], 1)

    def test_drift_check_waits_for_the_first_deployment(self):
        """A missing record is normal only while there is no state either."""
        self.state = []
        self.failing = {"aws ssm get-parameter": "An error occurred (ParameterNotFound) when calling the GetParameter operation"}
        self.assertEqual(self.main("read-release")[0], 0)
        self.assertEqual(self.outputs(), {"release": ""})
        self.assertFalse(self.messages)
        for name, failing in (("no access", {"aws ssm get-parameter": "An error occurred (AccessDenied) when calling"}),
                              ("unknown state", self.failing | {"aws s3api list-objects-v2": "An error occurred (AccessDenied) when"})):
            with self.subTest(name), mock.patch.object(self, "failing", failing):
                self.messages.clear()
                self.assertEqual(self.main("read-release")[0], 1)
                self.assertIn("drift check could not run", self.messages[0][0])

    def drift(self):
        self.calls.clear()
        self.messages.clear()
        status, public = self.main("drift", "/deployed/infra/terraform")
        self.assertFalse(self.ran("terraform", "apply"))
        self.assertEqual({Path(call[-1].removeprefix("-out=")).stem for call in self.ran("terraform", "plan")}, {"audit", "platform"})
        return status, public

    def test_drift_is_reported_and_never_corrected(self):
        self.plan_status = {"audit": 0, "platform": 0}
        self.assertEqual(self.drift()[0], 0)
        self.assertFalse(self.messages)
        self.plan_status["platform"] = 2
        status, public = self.drift()
        self.assertEqual(status, 1)
        self.assertIn("**audit:** no drift", public)
        self.assertIn("**platform:** drift", public)
        self.assertIn("update: aws_ssm_parameter.release", self.messages[0][1])

    def test_drift_check_reports_failures_and_broken_alerts(self):
        self.plan_status = {"audit": 0, "platform": 0}
        for name, patch in (("not confirmed", {"pending": "true"}),
                            ("no recent delivery", {"trail": self.trail | {"LatestDeliveryTime": pipeline.time.time() - 3 * 86400}}),
                            ("stopped", {"trail": self.trail | {"IsLogging": False}}),
                            ("another subscriber", {"topic": {"SubscriptionsConfirmed": "2", "SubscriptionsPending": "0"}}),
                            ("no access", {"failing": {"terraform plan": "x"}})):
            with self.subTest(name), mock.patch.multiple(self, **patch):
                self.assertEqual(self.drift()[0], 1)
                self.assertIn("needs attention", self.messages[0][0])

    def test_drift_check_accepts_the_delivery_of_the_previous_day(self):
        self.plan_status = {"audit": 0, "platform": 0}
        self.trail["LatestDeliveryTime"] = pipeline.time.time() - 30 * 3600
        self.assertEqual(self.drift()[0], 0)

    def test_drift_check_plans_the_code_of_the_release(self):
        folders = []
        run = self.fake
        with mock.patch.object(pipeline.subprocess, "run", lambda c, **o: folders.append(o.get("cwd")) or run(c, **o)):
            self.drift()
        self.assertEqual({folder for folder in folders if folder},
                         {Path("/deployed/infra/terraform/audit"), Path("/deployed/infra/terraform/platform")})


def expand(text):
    """Replace YAML aliases with the text of their anchors, so that each job can be read alone."""
    for name in re.findall(r"&([\w-]+)", text):
        found = re.search(rf"^( *)(- |[\w-]+: )&{name}\n((?:\1 +.*\n|\n)*)", text, re.M)
        indent, start, body = found.groups()
        text = text.replace(found.group(0), f"{indent}{start.rstrip()}\n{body}")
        text = re.sub(rf"^( *)(- |[\w-]+: )\*{name}$", lambda m: f"{m.group(1)}{m.group(2).rstrip()}\n{body.rstrip()}", text, flags=re.M)
    return text


def read_jobs(name):
    text = expand((ROOT / ".github/workflows" / name).read_text(encoding="utf-8"))
    assert not re.search(r"^ *(- |[\w-]+: )[*&]", text, re.M), "An alias was not replaced"
    head, jobs = text.split("\njobs:\n")
    return head, {match[1]: match[2] for match in re.finditer(r"^  ([\w-]+):\n(.*?)(?=^  \S|\Z)", jobs, re.S | re.M)}


class Workflows(unittest.TestCase):
    """Rules that keep AWS access behind the right trigger, environment and approval."""

    ROLES = {"plan": "platform-plan", "audit": "platform-audit", "deploy": "platform-deploy"}
    EXPECTED = {
        "release.yml": {
            "verify-release": (None, "verify-release"), "plan-audit": ("plan", "plan audit"),
            "apply-audit": ("audit", "apply audit"), "check-audit": ("plan", "check audit"),
            "plan-platform": ("plan", "plan platform"), "apply-platform": ("deploy", "apply platform"),
            "check-platform": ("plan", "check platform"), "report": ("plan", "report"),
        },
        "drift.yml": {"find-release": (None, "find-release"), "drift": ("plan", "read-release|drift")},
    }

    def setUp(self):
        self.files = {name: read_jobs(name) for name in self.EXPECTED}

    def test_every_job_has_one_role_in_its_own_environment(self):
        for file, expected in self.EXPECTED.items():
            _, jobs = self.files[file]
            self.assertEqual(set(jobs), set(expected))
            for name, (role, commands) in expected.items():
                with self.subTest(file, job=name):
                    job = jobs[name]
                    self.assertEqual(re.findall(r"^    environment: (.+)$", job, re.M), [self.ROLES[role]] if role else [])
                    self.assertEqual(re.findall(r"role-to-assume: (.+)$", job, re.M),
                                     [f"arn:aws:iam::${{{{ secrets.AWS_ACCOUNT_ID }}}}:role/vora-platform-{role}"] if role else [])
                    permissions = re.search(r"^    permissions:\n((?:      .+\n)+)", job, re.M).group(1).split("\n")
                    self.assertEqual([item.strip() for item in permissions if item],
                                     ["contents: read"] + (["id-token: write"] if role else []))
                    found = re.findall(r"run: python3 -I infra/terraform/pipeline\.py (.+)$", job, re.M)
                    self.assertEqual([re.sub(r' "\$.*', "", item) for item in found], commands.split("|"))
                    if role:
                        self.assertIn("mask-aws-account-id: true", job)
                    else:
                        self.assertNotIn("secrets.", job)

    def test_environments_match_the_bootstrap_stack(self):
        identity = (ROOT / "infra/terraform/bootstrap/identity.tf").read_text(encoding="utf-8")
        block = re.search(r"github_environments = \{\n(.*?)\n  \}", identity, re.S).group(1)
        found = dict(re.findall(r'(\w+) += "\$\{var\.project\}-(\w+)"', block))
        self.assertEqual({role: f"platform-{name}" for role, name in found.items()}, self.ROLES)

    def test_triggers(self):
        head, _ = self.files["release.yml"]
        self.assertIn("\non:\n  release:\n    types:\n      - published\n\npermissions: {}\n", head)
        self.assertIn("\nconcurrency:\n  group: release\n  cancel-in-progress: false\n", head)
        head, _ = self.files["drift.yml"]
        self.assertRegex(head, r'\non:\n  schedule:\n    - cron: "\d+ \d+ \* \* \*".*\n  workflow_dispatch:\n\npermissions: \{\}\n')

    def test_apply_uses_the_plan_of_its_own_stack_after_approval(self):
        _, jobs = self.files["release.yml"]
        for stack in ("audit", "platform"):
            job = jobs[f"apply-{stack}"]
            for setting, value in (("KEY", "key"), ("VERSION", "version"), ("DIGEST", "digest")):
                self.assertIn(f"PLAN_{setting}: ${{{{ needs.plan-{stack}.outputs.{value} }}}}\n", job)
            self.assertIn(f"needs.plan-{stack}.outputs.changed == 'true'", job)
            self.assertIn("steps.plan.outputs.digest", jobs[f"plan-{stack}"])
            # The Owner compares this code with the one in the message.
            self.assertIn("\n      code: ${{ steps.plan.outputs.code }}\n", jobs[f"plan-{stack}"])
            self.assertTrue(job.startswith(f"    name: Apply {stack}, plan ${{{{ needs.plan-{stack}.outputs.code }}}}\n"), job[:90])

    def test_order(self):
        """The platform stack is planned only after the audit stack was checked."""
        _, jobs = self.files["release.yml"]
        needs = {}
        for name, job in jobs.items():
            found = re.search(r"^    needs:(?: (.+)|\n((?:      - .+\n)+))", job, re.M)
            needs[name] = set(re.findall(r"[\w-]+[a-z]", found.group(0).split("needs:")[1])) if found else set()
        self.assertEqual(needs, {
            "verify-release": set(), "plan-audit": {"verify-release"}, "apply-audit": {"plan-audit"},
            "check-audit": {"plan-audit", "apply-audit"}, "plan-platform": {"check-audit"}, "apply-platform": {"plan-platform"},
            "check-platform": {"plan-platform", "apply-platform"}, "report": pipeline.JOBS})
        self.assertIn("needs.check-audit.result == 'success'", jobs["plan-platform"])
        self.assertIn("needs.plan-platform.result == 'success'", jobs["apply-platform"])
        for stack in ("audit", "platform"):
            self.assertRegex(jobs[f"check-{stack}"], rf"(?s)needs\.plan-{stack}\.result == 'success' &&\s+"
                             rf"\(needs\.apply-{stack}\.result == 'success' \|\| needs\.plan-{stack}\.outputs\.changed == 'false'\)")
        # Code that failed the first check must not get AWS credentials.
        self.assertIn("\n    if: always() && needs.verify-release.result == 'success'\n", jobs["report"])

    def test_drift_check_compares_the_deployed_release(self):
        job = self.files["drift.yml"][1]["drift"]
        self.assertIn("ref: refs/tags/${{ steps.deployed.outputs.release }}\n          path: deployed\n", job)
        self.assertIn('pipeline.py drift "$GITHUB_WORKSPACE/deployed/infra/terraform"', job)
        self.assertIn("RELEASE: ${{ steps.deployed.outputs.release }}", job)
        self.assertEqual(job.count("        if: steps.deployed.outputs.release != ''\n"), 2)

    def test_nothing_private_is_published_or_hardcoded(self):
        for path in sorted((ROOT / ".github/workflows").glob("*.y*ml")):
            text = path.read_text(encoding="utf-8")
            with self.subTest(path.name):
                self.assertNotRegex(text, r"\b\d{12}\b")
                self.assertNotRegex(text, r"[\w.]+@[\w-]+\.(com|net|org)\b")
                self.assertNotIn("upload-artifact", text)
                self.assertNotIn("continue-on-error", text)
                for script in re.findall(r"run: (\|\n(?:          .*\n|\n)+|.+)", text):
                    self.assertNotIn("${{", script, "Pass values through env")

    def test_other_workflows_have_no_aws_access(self):
        for path in sorted((ROOT / ".github/workflows").iterdir()):
            text = path.read_text(encoding="utf-8")
            with self.subTest(path.name):
                self.assertNotIn("pull_request_target", text)
                self.assertNotIn("workflow_run", text)
                if path.name not in self.EXPECTED:
                    for item in ("id-token", "secrets.", "environment:", "configure-aws-credentials"):
                        self.assertNotIn(item, text)
