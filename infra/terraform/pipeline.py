# Copyright 2026 Chathuranga Sudusinghe
# SPDX-License-Identifier: Apache-2.0
"""Commands of the release and drift workflows.

Workflow logs are public. This script prints only status and, for each plan, its
code, digest, storage key, object versions and resource counts. Terraform and AWS
output goes to the private plan bucket. The full plan and other details for the
Owner go to the private alert topic.

GitHub Actions runs it. Do not run it by hand:
    python3 -I infra/terraform/pipeline.py COMMAND [STACK]
"""
import argparse
import contextlib
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT, ENVIRONMENT, REGION = "platform", "shared", "ap-south-1"
STACKS = ("audit", "platform")
STABLE = re.compile(r"v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
JOBS = {
    "verify-release", "plan-audit", "apply-audit", "check-audit", "plan-platform", "apply-platform", "check-platform",
}

# CloudTrail delivers log files about every five minutes:
# https://docs.aws.amazon.com/awscloudtrail/latest/userguide/get-and-view-cloudtrail-log-files.html
DELIVERY_AGE, WAIT, PAUSE = 3600, 1200, 30

# The daily drift check causes events itself, so a working trail is never older than
# this, even when one scheduled run is late.
DRIFT_DELIVERY_AGE = 2 * 24 * 3600

# SNS accepts 256 KB, and Linux accepts 128 KB for one argument of a command:
# https://docs.aws.amazon.com/sns/latest/api/API_Publish.html
# This limit is for the complete message. A longer one is replaced by a short one.
MESSAGE_SIZE = 100_000

# Seconds for one request to AWS. A slow service must not use up the time of the job.
REQUEST_TIME = 60
SUBSCRIPTION = "aws_sns_topic_subscription.owner"


class Stop(Exception):
    """Ends the command. The message is public. The code is the error code of AWS, if any."""

    code = None


def setting(name, pattern=r".+"):
    value = os.environ.get(name, "")
    if not re.fullmatch(pattern, value):
        raise Stop(f"{name} is missing or invalid.")
    return value


def usable_version(value):
    """S3 describes version IDs only as opaque UTF-8 text of up to 1,024 bytes:
    https://docs.aws.amazon.com/AmazonS3/latest/userguide/versioning-workflows.html
    """
    return value not in ("", "null") and value.isprintable() and len(value.encode()) <= 1024


def account():
    return setting("AWS_ACCOUNT_ID", "[0-9]{12}")


def release():
    return setting("RELEASE", STABLE.pattern)


def bucket(kind):
    return f"vora-terraform-{kind}-{account()}-{REGION}-an"


def state_key(stack):
    return f"{PROJECT}/{ENVIRONMENT}/{stack}/terraform.tfstate"


def topic():
    return f"arn:aws:sns:{REGION}:{account()}:vora-{PROJECT}-alerts"


def run_name():
    return f"{setting('GITHUB_RUN_ID', '[0-9]+')}-{setting('GITHUB_RUN_ATTEMPT', '[0-9]+')}"


def run_url():
    return f"{setting('GITHUB_SERVER_URL')}/{setting('GITHUB_REPOSITORY')}/actions/runs/{setting('GITHUB_RUN_ID', '[0-9]+')}"


def publish(text, prefix=""):
    """Show a line in the log and on the page of the run. Both are public."""
    print(f"{prefix}{text}", flush=True)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as summary:
            summary.write(f"{text}\n\n")


def output(**values):
    with open(setting("GITHUB_OUTPUT"), "a", encoding="utf-8") as file:
        file.writelines(f"{name}={value}\n" for name, value in values.items())


class Work:
    """Temporary folder of the job, and the private log of one task."""

    def __init__(self, task):
        self.folder = Path(setting("RUNNER_TEMP"))
        self.log = self.folder / f"{task}.log"

    def run(self, *command, name, cwd=None, accept=(0,), log_output=True, timeout=None):
        """Run a command and return its status and output. Print neither."""
        try:
            result = subprocess.run(command, cwd=cwd, capture_output=True, text=True, errors="replace", timeout=timeout)
        except subprocess.TimeoutExpired:
            raise Stop(f"{name} took longer than {timeout} seconds.") from None
        with open(self.log, "a", encoding="utf-8") as log:
            log.write(f"== {name}: exit status {result.returncode}\n{result.stdout if log_output else ''}{result.stderr}\n")
        if result.returncode not in accept:
            # The error code of AWS says what went wrong without naming a resource.
            code = re.search(r"An error occurred \((\w+)\)", result.stderr)
            reason = f" ({code.group(1)})" if code else ""
            error = Stop(f"{name} failed with exit status {result.returncode}{reason}.")
            error.code = code and code.group(1)
            raise error
        return result.returncode, result.stdout

    def aws(self, service, operation, *arguments, timeout=None):
        """Run one AWS CLI operation and return its JSON result."""
        command = ("aws", service, operation, "--region", REGION, "--output", "json", *arguments)
        _, text = self.run(*command, name=f"aws {service} {operation}", timeout=timeout)
        return json.loads(text) if text.strip() else {}

    def store(self, path, key):
        """Upload a file to the private plan bucket and return its version."""
        result = self.aws("s3api", "put-object", "--bucket", bucket("plans"), "--key", key, "--body", str(path),
                          "--expected-bucket-owner", account())
        version = result.get("VersionId", "")
        if not usable_version(version):
            raise Stop("The plan bucket did not return a usable object version.")
        return version


@contextlib.contextmanager
def private_log(stack, command):
    """Keep the log of the work in private storage, also when it fails."""
    work = Work(f"{stack}-{command}")
    try:
        yield work
    finally:
        if work.log.exists():
            key = f"{PROJECT}/{ENVIRONMENT}/{stack}/logs/{run_name()}-{command}.txt"
            try:
                work.store(work.log, key)
                print(f"The private log is {key} in the plan bucket.", flush=True)
            except Stop as error:
                print(f"::warning::The private log was not stored. {error}", flush=True)


def terraform(work, *arguments, code, stack, **options):
    os.environ["TF_IN_AUTOMATION"] = "true"
    return work.run("terraform", *arguments, name=f"terraform {arguments[0]}", cwd=Path(code) / stack, **options)


def initialize(work, stack, code):
    settings = {
        "bucket": bucket("state"),
        "key": state_key(stack),
        "region": REGION,
        "encrypt": "true",
        "use_lockfile": "true",
        "allowed_account_ids": json.dumps([account()]),
    }
    terraform(work, "init", "-input=false", "-lockfile=readonly", "-no-color",
              *(f"-backend-config={name}={value}" for name, value in settings.items()), code=code, stack=stack)


def make_plan(work, stack, version, code=HERE):
    """Plan a stack. Return the file, the resources, those that change and whether anything changes."""
    os.environ["TF_VAR_aws_account_id"] = account()
    if stack == "audit":
        os.environ["TF_VAR_alert_email"] = setting("ALERT_EMAIL")
    else:
        os.environ["TF_VAR_release"] = version
    path = work.folder / f"{stack}.tfplan"
    initialize(work, stack, code)
    status, _ = terraform(work, "plan", "-input=false", "-lock-timeout=5m", "-no-color", "-detailed-exitcode",
                          f"-out={path}", code=code, stack=stack, accept=(0, 2))
    _, text = terraform(work, "show", "-json", str(path), code=code, stack=stack, log_output=False)
    resources = {item["address"]: item["change"] for item in json.loads(text).get("resource_changes", [])}
    changes = [(address, item["actions"]) for address, item in resources.items() if item["actions"] not in (["no-op"], ["read"])]
    return path, resources, changes, status == 2


def describe(changes):
    return "\n".join(f"- {'/'.join(actions)}: {address}" for address, actions in changes) or "- outputs only"


def subscribers(work, **options):
    """Count the addresses of the alert topic, with those that are not confirmed yet."""
    attributes = work.aws("sns", "get-topic-attributes", "--topic-arn", topic(), **options).get("Attributes", {})
    counts = [str(attributes.get(name, "")) for name in ("SubscriptionsConfirmed", "SubscriptionsPending")]
    if not all(re.fullmatch("[0-9]+", count) for count in counts):
        raise Stop("Amazon SNS did not return the number of subscriptions.")
    return sum(map(int, counts))


def notify(work, subject, message, short="The details are in the private logs in the plan bucket.", has_plan=False):
    """Send a private message. A failure never hides or changes the result of the run."""
    end = f"\n\nRun: {run_url()}"
    if len((message + end).encode()) > MESSAGE_SIZE:
        message = f"The full message is too long to send.\n\n{short}"
    try:
        if has_plan and subscribers(work, timeout=REQUEST_TIME) > 1:
            message = ("The alert topic has more than one subscription, so this message does not contain the plan.\n"
                       "Do not approve it before you know why. The page of the run shows where the plan is stored.")
        work.aws("sns", "publish", "--topic-arn", topic(), "--subject", f"VORA: {subject}"[:99], "--message", message + end,
                 timeout=REQUEST_TIME)
        print("Amazon SNS accepted the message.", flush=True)
    except (Stop, OSError) as error:
        # Before the first deployment of the audit stack, the topic does not exist.
        reason = error if isinstance(error, Stop) else "The command could not start."
        print(f"::warning::Delivery of the message is not confirmed. {reason}", flush=True)


def verify_release():
    """Accept only a stable release of a commit on main."""
    tag = release()
    if os.environ.get("PRERELEASE") != "false" or os.environ.get("GITHUB_REF") != f"refs/tags/{tag}":
        raise Stop("Only a published stable release can be deployed.")
    if subprocess.run(["git", "merge-base", "--is-ancestor", "HEAD", "origin/main"]).returncode:
        raise Stop("The release commit is not on main.")
    publish(f"Release {tag} is stable and its commit is on main.")


def plan(stack):
    """Create the plan, store it and report what identifies it."""
    with private_log(stack, "plan") as work:
        path, _, changes, changed = make_plan(work, stack, release())
        if not changed:
            output(changed="false")
            publish(f"**{stack}:** no changes. No approval is needed.")
            return
        _, text = terraform(work, "show", "-no-color", str(path), code=HERE, stack=stack)
        readable = work.folder / f"{stack}.txt"
        readable.write_text(text, encoding="utf-8")

        folder = f"{PROJECT}/{ENVIRONMENT}/{stack}/plans/{run_name()}"
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        version = work.store(path, f"{folder}/plan.tfplan")
        # The approval must rest on this exact text, so its version is shown as well.
        text_version = work.store(readable, f"{folder}/plan.txt")
        # The waiting job and the message show the same short code, so a message from
        # an earlier attempt of the run cannot be mistaken for the waiting plan.
        code = f"{digest[:8]}-{setting('GITHUB_RUN_ATTEMPT', '[0-9]+')}"
        output(changed="true", key=f"{folder}/plan.tfplan", version=version, digest=digest, code=code)

        # A replacement counts as one addition and one deletion, as in Terraform.
        added, updated, deleted = (sum(name in actions for _, actions in changes) for name in ("create", "update", "delete"))
        publish(f"**{stack}:** {added} to add, {updated} to change, {deleted} to destroy. Plan code: `{code}`. SHA-256: `{digest}`")
        publish(f"Readable plan: `{folder}/plan.txt`, version `{text_version}`, in the plan bucket.")
        guide = (f"Open the run below. Approve only if the waiting job shows the plan code {code}.\n"
                 "Another code means that the plan was created again. Then this message is out of date, and the page\n"
                 "of the run shows where the new plan is stored.\n\n"
                 f"Plan SHA-256: {digest}\n"
                 f"Stored as: {folder}/plan.txt, version {text_version}, in the bucket {bucket('plans')}")
        notify(work, f"Approve plan {code}? {stack} {release()}",
               f"Release {release()} changes the {stack} stack:\n{describe(changes)}\n\n{guide}\n\n{text}",
               short=f"Release {release()} changes the {stack} stack. Read the plan in the plan bucket first.\n\n{guide}",
               has_plan=True)


def apply(stack):
    """Apply exactly the approved plan: one object version with one digest."""
    key = setting("PLAN_KEY", rf"{PROJECT}/{ENVIRONMENT}/{stack}/plans/[0-9]+-[0-9]+/plan\.tfplan")
    version = setting("PLAN_VERSION")
    if not usable_version(version):
        raise Stop("PLAN_VERSION is missing or invalid.")
    digest = setting("PLAN_DIGEST", "[0-9a-f]{64}")
    with private_log(stack, "apply") as work:
        path = work.folder / f"{stack}.tfplan"
        work.aws("s3api", "get-object", "--bucket", bucket("plans"), "--key", key, f"--version-id={version}",
                 "--expected-bucket-owner", account(), str(path))
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise Stop("The stored plan is not the approved plan. Nothing was applied.")
        initialize(work, stack, HERE)
        terraform(work, "apply", "-input=false", "-lock-timeout=5m", "-no-color", str(path), code=HERE, stack=stack)
        publish(f"**{stack}:** the approved plan was applied. SHA-256: `{digest}`")


def seconds_since(value):
    """Return the age of a time that the AWS CLI printed as ISO 8601 or as a number."""
    try:
        moment = float(value)
    except ValueError:
        moment = datetime.datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()
    return time.time() - moment


def audit_problem(work, resources, age):
    """Return why the audit trail or its alerts do not work, or None."""
    status = work.aws("cloudtrail", "get-trail-status", "--name",
                      f"arn:aws:cloudtrail:{REGION}:{account()}:trail/vora-{PROJECT}-audit", timeout=REQUEST_TIME)
    if status.get("IsLogging") is not True:
        return "The audit trail is not logging."
    if status.get("LatestDeliveryError") or status.get("LatestDigestDeliveryError"):
        return "The audit trail cannot deliver its log files."
    delivered = status.get("LatestDeliveryTime")
    if not delivered or seconds_since(str(delivered)) > age:
        return "The audit trail has not delivered a recent log file."
    # The Owner's own subscription. Another confirmed subscriber does not count.
    subscription = ((resources.get(SUBSCRIPTION) or {}).get("after") or {}).get("arn")
    if not subscription:
        return "The subscription of the alert email address does not exist."
    attributes = work.aws("sns", "get-subscription-attributes", "--subscription-arn", subscription,
                          timeout=REQUEST_TIME).get("Attributes", {})
    if attributes.get("PendingConfirmation") != "false":
        return "The alert email address is not confirmed. Open the link in the message from AWS, then re-run the failed jobs."
    # The count can be late, so a lower number is not a problem.
    if subscribers(work, timeout=REQUEST_TIME) > 1:
        return "The alert topic has more than one subscription. Only the address of the Owner may receive messages."
    return None


def current_audit_problem(work, resources):
    """Treat a failed request as a problem, so that the check tries again until its deadline."""
    try:
        return audit_problem(work, resources, DELIVERY_AGE)
    except Stop as error:
        return str(error)


def check(stack):
    """After a deployment, confirm that AWS matches the release and that the stack works."""
    with private_log(stack, "check") as work:
        _, resources, _, changed = make_plan(work, stack, release())
        if changed:
            raise Stop(f"The {stack} stack does not match the release.")
        if stack == "audit":
            deadline = time.monotonic() + WAIT
            while problem := current_audit_problem(work, resources):
                if time.monotonic() >= deadline:
                    raise Stop(problem)
                print(f"{problem} Checking again.", flush=True)
                time.sleep(PAUSE)
        elif deployed_release(work) != release():
            raise Stop("The release record does not show this release.")
        publish(f"**{stack}:** verified. AWS matches the release.")


def deployed_release(work):
    value = work.aws("ssm", "get-parameter", "--name", f"/vora/{PROJECT}/release").get("Parameter", {}).get("Value", "")
    if not STABLE.fullmatch(value):
        raise Stop("The release record is not a stable version.")
    return value


def report():
    """Send the result of the release."""
    results = {name: job["result"] for name, job in json.loads(setting("NEEDS", r"(?s).+")).items()}
    # An apply job is skipped when its plan has no changes.
    passed = set(results) == JOBS and all(
        result == "success" or result == "skipped" and name.startswith("apply-") for name, result in results.items())
    lines = "\n".join(f"- {name}: {result}" for name, result in results.items())
    tag = os.environ.get("RELEASE", "")
    tag = tag if STABLE.fullmatch(tag) else "(invalid version)"
    text = f"Release {tag} is deployed and verified." if passed else f"Release {tag} was NOT completed."
    publish(text)
    notify(Work("report"), f"{tag} {'deployed' if passed else 'FAILED or rejected'}",
           f"{text}\n{lines}" + ("" if passed else "\n\nThe private logs are in the plan bucket. Nothing is rolled back."))


def find_release():
    """Tell whether any stable release exists. Before the first one, there is nothing to check."""
    tags = subprocess.run(["git", "tag", "--list"], check=True, capture_output=True, text=True).stdout.split()
    exists = any(STABLE.fullmatch(tag) for tag in tags)
    output(exists=str(exists).lower())
    publish("A release exists." if exists else "There is no release yet, so nothing is checked.")


def state_exists(work, stack):
    found = work.aws("s3api", "list-objects-v2", "--bucket", bucket("state"), "--prefix", state_key(stack), "--max-keys", "1",
                     "--expected-bucket-owner", account())
    return any(item["Key"] == state_key(stack) for item in found.get("Contents", []))


def read_release():
    """Find the code to compare with AWS: the deployed release, not the newest code.

    A release can exist before the first deployment, for example while it waits for
    approval. Then there is neither a record nor a state, and nothing is checked.
    """
    work = Work("read-release")
    try:
        try:
            value = deployed_release(work)
        except Stop as error:
            if error.code != "ParameterNotFound" or state_exists(work, "platform"):
                raise
            output(release="")
            publish("No release has been deployed yet, so nothing is checked.")
            return
    except Stop as error:
        notify(work, "drift check could not run", f"The deployed release is unknown. {error}")
        raise
    output(release=value)
    publish(f"Deployed release: {value}")


def drift(code):
    """Compare AWS with the deployed release. Report differences and change nothing."""
    findings = {}
    for stack in STACKS:
        try:
            with private_log(stack, "drift") as work:
                _, resources, changes, changed = make_plan(work, stack, release(), code)
                if changed:
                    findings[stack] = ("drift", describe(changes))
                elif stack == "audit" and (problem := audit_problem(work, resources, DRIFT_DELIVERY_AGE)):
                    findings[stack] = ("problem", problem)
        except Stop as error:
            findings[stack] = ("check failed", str(error))
        publish(f"**{stack}:** {findings.get(stack, ['no drift'])[0]}")
    if findings:
        details = "\n\n".join(f"{stack}: {status}\n{text}" for stack, (status, text) in findings.items())
        notify(Work("report"), "drift check needs attention",
               f"AWS was compared with release {release()}. Nothing was changed.\n\n{details}\n\n"
               "If a release is waiting for approval, a difference in the audit stack can be part of it.")
        raise Stop("AWS does not match the deployed release, or a check failed.")


def main():
    parser = argparse.ArgumentParser(description="Commands of the release and drift workflows.")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("verify-release", "report", "find-release", "read-release"):
        commands.add_parser(name)
    for name in ("plan", "apply", "check"):
        commands.add_parser(name).add_argument("stack", choices=STACKS)
    commands.add_parser("drift").add_argument("code", help="infra/terraform folder of the deployed release")
    arguments = vars(parser.parse_args())
    command = globals()[arguments.pop("command").replace("-", "_")]
    try:
        command(*arguments.values())
    except Stop as error:
        publish(error, prefix="::error::")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
