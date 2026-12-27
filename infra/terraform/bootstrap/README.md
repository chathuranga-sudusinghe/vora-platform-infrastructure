# Bootstrap

Creates the shared base of the platform: the S3 bucket for Terraform state, a private bucket for saved plans, a policy that separates secrets by project, and, once the [repository is set](#github-access), the GitHub OIDC provider and pipeline roles. The decisions are in [ADR 0002](../../../docs/decisions/0002-state-and-bootstrap.md) and [ADR 0004](../../../docs/decisions/0004-identity-and-secrets.md).

**Status:** implemented and tested offline. It has not been run against AWS.

> **Use a fresh clone.** Never run this stack in a folder that holds `.terraform/`, state or plan files from another AWS account. Terraform could contact that backend or offer to migrate its state.

## Inputs

| Name | Default | Purpose |
| --- | --- | --- |
| `aws_account_id` | None, required | Approved 12-digit account ID |
| `aws_region` | `ap-south-1` | Region of the state bucket |
| `project` | `platform` | Project segment of the state key |
| `environment` | `shared` | Environment segment of the state key |
| `state_bucket_prefix` | `vora-terraform-state` | Start of the state bucket name |
| `plan_bucket_prefix` | `vora-terraform-plans` | Start of the plan bucket name |
| `plan_retention_days` | `7` | Days until a saved plan can expire, from 1 to 30 |
| `github_repository` | None | Names and IDs of the repository that may use the pipeline roles. Without it, GitHub has no access. |

Each bucket is named `<prefix>-<account-id>-<region>-an`. Amazon S3 reserves this [account regional format](https://docs.aws.amazon.com/AmazonS3/latest/userguide/gpbucketnamespaces.html) for the account, so another account cannot claim the name. The Regions `me-central-1` and `me-south-1` do not support it and are rejected. Only the standard AWS partition is supported.

Input validation checks the Region's format and rejects unsupported partitions and Regions. It cannot tell whether a well-formed Region exists or is enabled. The AWS provider checks the Region name when it runs, and AWS rejects requests to an [opt-in Region](https://docs.aws.amazon.com/accounts/latest/reference/manage-acct-regions.html) that the account has not enabled. Confirm the Region in the account before planning.

The account, Region and prefix cannot be changed after the bucket is created, because each change would replace the bucket. Changing `project` or `environment` does not move existing state. See [changing the state key](#changing-the-state-key).

## Outputs

| Name | Content |
| --- | --- |
| `terraform_state_bucket_name`, `terraform_state_bucket_arn`, `terraform_state_region` | State bucket details |
| `bootstrap_state_migration_key` | State key of this stack |
| `bootstrap_backend_config` | Complete backend settings for this stack, without credentials |
| `terraform_plan_bucket_name` | Bucket for saved plans |
| `platform_state_key` | State key that the pipeline roles can use |
| `github_environments`, `pipeline_role_arns` | GitHub environment and ARN of each pipeline role |
| `project_secrets_read_policy_arn` | Policy for project roles that read secrets |

## Controls

| Control | What it does | Verified so far |
| --- | --- | --- |
| Versioning, SSE-S3 encryption, four public access blocks, bucket-owner enforcement | Protects the bucket and keeps earlier state versions | Mock-tested |
| TLS-only bucket policy | Denies requests to the bucket and its objects without TLS | Policy content mock-tested |
| Account regional bucket name | AWS lets only the named account create the bucket | Name and namespace mock-tested |
| Caller identity check | A precondition on the bucket stops the plan when the active credentials belong to another account | Mock-tested |
| Provider `allowed_account_ids` | The AWS provider refuses credentials for another account | Static inspection |
| Backend `allowed_account_ids` | The S3 backend refuses backend credentials for another account. It does not check who owns the bucket. | Generated text mock-tested |
| Backend `use_lockfile` | Uses S3 native lock files | Generated text mock-tested |
| `prevent_destroy` | Terraform rejects a plan that would destroy or replace the bucket while the setting is in the configuration | Static inspection |
| `force_destroy = false` | The provider does not empty the bucket in order to delete it | Mock-tested, and also the provider default |
| Plan bucket | The same protections as the state bucket, except `prevent_destroy` and the caller identity check. A plan expires after `plan_retention_days`. Its data can then be deleted one day after that version is replaced or expires. S3 [rounds these times up to the next midnight UTC](https://docs.aws.amazon.com/AmazonS3/latest/userguide/intro-lifecycle-rules.html), and [removal can take longer](https://docs.aws.amazon.com/AmazonS3/latest/userguide/lifecycle-expire-general-considerations.html). | Mock-tested |
| OIDC trust | Accepts only the exact repository, its immutable IDs, the environment and the AWS audience | Complete policy mock-tested |
| Role policies | The plan role reads, holds the state lock and stores plans. The deploy role creates and updates only the platform state and the release record, and cannot delete either. Both roles can list object names in the state bucket, but read only the platform state. | Complete policies mock-tested |
| Permission boundary | Denies everything except S3, the identity check and the listed parameter actions. In S3 it denies everything except the platform state, its lock and saved plans, so bucket settings and audit logs stay out of reach. | Complete policy mock-tested |
| Secrets policy | A role reads only `<project>/<environment>/` secrets that match its own tags | Policy mock-tested |
| Default tags | Applies the platform tags | Tag values mock-tested, provider setting inspected |

**No control has been verified in AWS.** The tests for [state](tests/bootstrap.tftest.hcl), [plans](tests/plan_storage.tftest.hcl) and [identity](tests/identity.tftest.hcl) use a mock provider and show what the configuration requests, not how AWS responds.

The [runbook tests](tests/runbook/test_runbook.py) run the guide's state comparison, backend metadata, key status, recovery, migration and restore drill commands. They use synthetic state and [stand-ins](tests/runbook/fake_cli.py) for `aws` and `terraform`. A change to a tested command block needs a matching test. Run them as described in [checks](../README.md#checks).

The two deletion settings act only within Terraform. Removing the resource from the configuration also removes `prevent_destroy`, and neither setting stops a person or role with enough AWS permissions from deleting objects, versions or an empty bucket. The pipeline roles have no such permission. The Owner's administrator access does.

## Backend lifecycle

The repository always keeps the local-first [`backend.tf`](backend.tf), so any new account can start from it. The S3 backend is enabled only in an isolated checkout that the Owner uses for live work.

| Situation | Backend | Procedure |
| --- | --- | --- |
| New account, no state bucket | Checked-in `backend.tf`, local state | Steps [1](#1-prepare-an-isolated-checkout) to [3](#3-wait-and-check-the-bucket) |
| Bucket created, state still local | S3 template with `-migrate-state`, once | Steps [4](#4-protect-the-recovery-copy) to [10](#10-final-plan-and-cleanup) |
| State already in S3, fresh checkout | S3 template, without migration | [Reconnecting a fresh checkout](#reconnecting-a-fresh-checkout) |

In a live checkout, `backend.tf` shows as modified because the template replaces it. Never stage or commit that change, `backend.tfbackend` or `terraform.tfvars`.

## Bootstrap procedure

Only the repository owner performs these steps, in the approved AWS bootstrap phase. **They have not been run against AWS.** Creating the bucket, migrating state, writing drill objects and deleting recovery copies each need separate authorization.

Before starting, confirm the new account, Region, budget alert and [temporary administrator access](#temporary-administrator-access). Also confirm that the Owner has reassessed the [accepted scan findings](../../../docs/adoption.md#accepted-scan-findings) on encryption keys and access logging. Use the same Terraform version throughout. The commands need the AWS CLI and Python 3.

State can contain sensitive values. Do not print it, share it or paste it into an issue.

**Stop at the first failure.** If a command fails or prints `STOP`, `unresolved`, `unsupported` or `mismatch`, do not continue, retry or repair anything until the cause is known. Use Bash, and leave `TF_WORKSPACE`, `TF_DATA_DIR` and every `TF_CLI_ARGS` variable unset.

### Temporary administrator access

[`aws login`](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sign-in.html) turns a console sign-in into temporary credentials, so no access key is needed. It requires AWS CLI 2.32.0 or later. The second profile passes these credentials to tools that cannot read the login session themselves.

```bash
aws login --profile vora-signin
aws configure set credential_process "aws configure export-credentials --profile vora-signin --format process" --profile vora
aws configure set region ap-south-1 --profile vora
export AWS_PROFILE=vora
```

The session is cached in the home folder, where any program of the same user can read it. Use a separate terminal, close AI tools first, and sign out when the work is done:

```bash
aws logout --profile vora-signin
```

### 1. Prepare an isolated checkout

Make a fresh clone for live work only and go to `infra/terraform/bootstrap`. This command must print nothing:

```bash
git status --short --ignored .
```

Create `terraform.tfvars`, which Git ignores:

```hcl
aws_account_id = "<account-id>"
aws_region     = "ap-south-1"
```

Set these values from the approved record, not from Terraform output, so that later checks are independent. `RECOVERY_DIR` must be a private, encrypted location outside every checkout.

```bash
umask 077
export ACCOUNT_ID="<account-id>"
export REGION="ap-south-1"
export BUCKET="vora-terraform-state-${ACCOUNT_ID}-${REGION}-an"
export KEY="platform/shared/bootstrap/terraform.tfstate"
export RECOVERY_DIR="<private-folder>"
mkdir -p "$RECOVERY_DIR"
```

Save the [check commands](#check-commands) to `RECOVERY_DIR`, then load them. In every new shell, set the same values again and repeat this line:

```bash
. "$RECOVERY_DIR/state_checks.sh"
```

### 2. Create the bucket with local state

```bash
terraform init -lockfile=readonly
terraform plan -out=bootstrap.tfplan
terraform show bootstrap.tfplan
```

Review the account, both bucket names and every resource. Leave `github_repository` unset at this step, so the plan contains no OIDC provider or role. After approval, apply that exact plan:

```bash
terraform apply bootstrap.tfplan
```

The local state is now the only copy. Keep it private and do not remove the folder.

### 3. Wait and check the bucket

**Wait at least 15 minutes after versioning is first enabled.** AWS [recommends this](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutBucketVersioning.html) before any object is written or deleted, because requests for new objects can fail with `404` until the change has spread. Migration writes both a state object and a lock object, so it must not start earlier.

Confirm the account, the bucket owner and versioning:

```bash
aws sts get-caller-identity --query Account --output text
aws s3api head-bucket --bucket "$BUCKET" --expected-bucket-owner "$ACCOUNT_ID"
aws s3api get-bucket-versioning --bucket "$BUCKET" --expected-bucket-owner "$ACCOUNT_ID"
```

Check encryption, public access blocks, ownership controls and the bucket policy in the same way with the matching `get-` commands. Then confirm that the state key and its lock key have never been used. The check needs a complete listing and fails if it finds any version or delete marker:

```bash
key_unused "$KEY" && key_unused "$KEY.tflock" && echo "keys are unused" || stop "state key check"
```

### 4. Protect the recovery copy

```bash
[ ! -e "$RECOVERY_DIR/pre-migration.tfstate" ] &&
  cp terraform.tfstate "$RECOVERY_DIR/pre-migration.tfstate" &&
  chmod 400 "$RECOVERY_DIR/pre-migration.tfstate" &&
  sha256sum "$RECOVERY_DIR/pre-migration.tfstate" > "$RECOVERY_DIR/pre-migration.sha256" &&
  check_recovery && compare_state terraform.tfstate "$RECOVERY_DIR/pre-migration.tfstate" || stop "recovery copy"
```

**Keep this copy until its deletion is authorized after step 10.** Migration can empty the working `terraform.tfstate`, so that file is not a recovery copy.

### 5. Migrate

After separate authorization, stop all other work on this stack. Generate the settings and check that they show the approved bucket, key, Region and account:

```bash
terraform output -raw bootstrap_backend_config > backend.tfbackend
cat backend.tfbackend
```

Then enable the backend and migrate. The first line checks the recovery copy, the workspace and both keys again:

```bash
check_recovery && default_workspace && key_unused "$KEY" && lock_free "$KEY" &&
  cp backend.tf.example backend.tf &&
  terraform init -lockfile=readonly -migrate-state -backend-config=backend.tfbackend &&
  check_backend "$KEY" || stop "migration"
```

Read the prompt before answering. It must describe copying the local state to the new, empty `s3` backend. If it mentions existing remote state or another location, answer `no` and stop. Do not use `-force-copy`, which skips the prompts. If anything fails, follow [interrupted migration](#interrupted-migration).

### 6. Verify the remote state independently

A successful `init` or an unchanged plan does not show which object supplied the state. Read it from a second fresh clone, prepared as in [reconnecting a fresh checkout](#reconnecting-a-fresh-checkout).

From the second clone, find the current version, then retrieve the state and compare it with the recovery copy:

```bash
STATE_VERSION=$(current_version "$KEY") &&
  verify_remote "$RECOVERY_DIR/remote.tfstate" &&
  echo "verified version: $STATE_VERSION" || stop "remote state verification"
```

`verify_remote` compares only after the recovery checksum, the backend settings, the default workspace and the state retrieval have all passed. The result must be `match`, which requires:

| Value | Required result |
| --- | --- |
| Lineage | Identical |
| Serial | A whole number, not lower than the recovery copy. Explain any increase. |
| Managed resources and outputs | Identical. Numbers are compared exactly, and `true` is not the same as `1`. |

Record the version ID. Any other result means that migration is not verified. Follow [interrupted migration](#interrupted-migration).

### 7. Verify locking

Use two checkouts that are connected to the remote state. In the first, hold the lock with an open console. It changes no resources:

```bash
terraform console
```

While it is open, run this in the second checkout:

```bash
terraform plan -lock-timeout=0s
```

It must fail with a state lock error. Then type `exit` in the console and run the plan again. It must now acquire the lock. Do not use `force-unlock` in this test. If the first plan succeeds, locking is not working and the backend must not be used.

### 8. Verify that the bootstrap state is recoverable

This step only reads the bootstrap state. It downloads the version recorded in step 6 and compares it with the recovery copy:

```bash
verify_version "$STATE_VERSION" "$RECOVERY_DIR/version.tfstate" || stop "version recovery"
```

### 9. Run an isolated restore drill

The drill restores an earlier version of its own state and never writes to the bootstrap key. It writes objects to the bucket, so it needs authorization. **Every attempt uses a new checkout and a new key.** If any check fails, end the attempt.

From the root of another fresh clone, create a folder in the ignored `tmp/` and a unique key:

```bash
mkdir -p tmp && mkdir tmp/restore-drill && cd tmp/restore-drill || stop "drill folder"
DRILL_KEY="platform/shared/restore-drill-$(date -u +%Y%m%d%H%M%S)-$(python3 -I -c 'import secrets; print(secrets.token_hex(4))')/terraform.tfstate"
echo "$DRILL_KEY"
```

Create `main.tf`. It uses a built-in resource and creates nothing in AWS:

```hcl
terraform {
  required_version = ">= 1.11, < 2.0"

  backend "s3" {}
}

variable "revision" {
  type = string
}

resource "terraform_data" "drill" {
  input = var.revision
}

output "revision" {
  value = terraform_data.drill.output
}
```

Generate the backend settings with the drill key as the only key, then initialize:

```bash
cat > backend.tfbackend <<EOF
bucket              = "$BUCKET"
key                 = "$DRILL_KEY"
region              = "$REGION"
encrypt             = true
use_lockfile        = true
allowed_account_ids = ["$ACCOUNT_ID"]
EOF
default_workspace && terraform init -input=false -backend-config=backend.tfbackend &&
  drill_ready || stop "drill backend"
```

`drill_ready` reads the settings that Terraform actually uses, not the file above. It requires the drill key, the default workspace and no other backend settings.

Create the first version. Both the state key and the lock key must be unused before Terraform writes anything:

```bash
VERSION_ONE= VERSION_TWO=
BOOTSTRAP_VERSION=$(current_version "$KEY") &&
  drill_ready && key_unused "$DRILL_KEY" && key_unused "$DRILL_KEY.tflock" &&
  terraform apply -var revision=one &&
  VERSION_ONE=$(current_version "$DRILL_KEY") || stop "first drill version"
```

Create the second version, only if the first is still current:

```bash
[ -n "$VERSION_ONE" ] && drill_ready && lock_free "$DRILL_KEY" &&
  [ "$(current_version "$DRILL_KEY")" = "$VERSION_ONE" ] &&
  terraform apply -var revision=two &&
  VERSION_TWO=$(current_version "$DRILL_KEY") &&
  [ "$VERSION_TWO" != "$VERSION_ONE" ] || stop "second drill version"
```

Make the first version current again, then read it through Terraform:

```bash
[ -n "$VERSION_ONE" ] && [ -n "$VERSION_TWO" ] && drill_ready && lock_free "$DRILL_KEY" &&
  [ "$(current_version "$DRILL_KEY")" = "$VERSION_TWO" ] &&
  aws s3api copy-object --bucket "$BUCKET" --key "$DRILL_KEY" --copy-source "$BUCKET/$DRILL_KEY?versionId=$VERSION_ONE" --expected-bucket-owner "$ACCOUNT_ID" --expected-source-bucket-owner "$ACCOUNT_ID" > /dev/null &&
  [ "$(terraform output -raw revision)" = one ] &&
  terraform plan -detailed-exitcode -var revision=one &&
  echo "drill restore passed" || stop "drill restore"
```

Finally, confirm that the bootstrap state has the same version and content as before the drill:

```bash
[ -n "$BOOTSTRAP_VERSION" ] && [ "$(current_version "$KEY")" = "$BOOTSTRAP_VERSION" ] &&
  verify_version "$BOOTSTRAP_VERSION" "$RECOVERY_DIR/after-drill.tfstate" &&
  echo "bootstrap state unchanged" || stop "bootstrap state after drill"
```

The drill passes only when the last two commands print their success messages. Record the time taken. Removing the drill objects is a separately authorized cleanup.

### 10. Final plan and cleanup

From a checkout that passed step 6, run the final configuration check:

```bash
terraform plan -detailed-exitcode
```

Exit code `0` means that the configuration, state and AWS agree. `1` is an error and `2` means that changes are pending. This check does not replace steps 6 to 9.

Record the result of every step privately. **Deleting local copies is a separate decision.** Request it only after steps 6 to 9 and this plan have passed. The request must name each file: the recovery folder, the state, backup and plan files of the first or interrupted checkout, and the drill checkout.

## GitHub access

Do this after the state is in S3 and the [restore drill](#9-run-an-isolated-restore-drill) has passed. The pipeline workflows must exist first, because the subject is checked with a real token.

**The audit trail must work first.** Its code is planned and will be part of this stack. Do not set `github_repository` until the Owner has confirmed that the trail is logging, that its latest delivery has no error, and that a recent log file is in the protected bucket. Otherwise the first deployment would not be recorded, and [alerts based on CloudTrail events](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-service-event-cloudtrail.html) could not work.

1. Create the GitHub environments `<project>-plan` and `<project>-deploy`, and protect them **before** any AWS trust exists. Every job that can enter an environment gets the same subject, so AWS cannot tell branches apart.
   - Limit both environments to the branches or tags that the workflows need.
   - Require a reviewer for `<project>-deploy`, and do not let administrators bypass the rules.
   - Confirm that a job from another branch cannot enter either environment.

2. Read the immutable IDs of the repository. They are public and are not credentials:

   ```bash
   gh api repos/<owner>/<repository> --jq '{owner_id: .owner.id, repository_id: .id}'
   ```

3. [Confirm the subject](../../../docs/security.md#identity-and-access) from a real token. It must match this format, where `<project>` is `platform` by default:

   ```text
   repo:<owner>@<owner-id>/<repository>@<repository-id>:environment:<project>-plan
   repo:<owner>@<owner-id>/<repository>@<repository-id>:environment:<project>-deploy
   ```

4. In a [reconnected checkout](#reconnecting-a-fresh-checkout), add the repository to `terraform.tfvars`:

   ```hcl
   github_repository = {
     owner         = "<owner>"
     owner_id      = "<owner-id>"
     name          = "<repository>"
     repository_id = "<repository-id>"
   }
   ```

5. Create, review and apply a saved plan as in [step 2](#2-create-the-bucket-with-local-state). It must add one OIDC provider, one boundary policy, two roles and two role policies, and change nothing else.

6. Check that access is denied where it should be: another branch or environment cannot use a role, the plan role cannot change a resource, and neither role can read the bootstrap state, change a bucket, use CloudTrail, EventBridge, SNS or IAM, or read a secret.

7. Before the first release, run `terraform init` and `terraform plan` for the `platform` stack through the plan workflow, while no platform state exists. Both must succeed. S3 reports a missing file as [404 only to a role that can list the bucket](https://docs.aws.amazon.com/AmazonS3/latest/API/API_HeadObject.html), and Terraform stops on 403.

## Adding a service to the pipeline

The pipeline deploys the `platform` stack automatically after approval. When that stack gains a service:

1. Add the exact actions and resources of the service to [`identity.tf`](identity.tf), and update the complete policies in the [identity tests](tests/identity.tftest.hcl). An S3 bucket also needs a change in `DenyOtherStorage`.
2. After the review, the Owner applies this stack once.
3. From then on, the pipeline deploys and updates the service without changes here.

## Project secrets

Name each secret `<project>/<environment>/<name>`. This stack creates no secret and stores no value.

A project role can read its own secrets when it has the policy from `project_secrets_read_policy_arn` and these two tags:

| Tag | Value |
| --- | --- |
| `secrets_project` | The project segment of the secret name |
| `secrets_environment` | The environment segment of the secret name |

Whoever controls these tags decides what the role can read. Before attaching the policy to a role, check both ways to set them:

- **Role tags:** do not give a workload or pipeline `iam:TagRole` or other IAM write access.
- **Session tags:** [tags passed at sign-in replace role tags](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_session-tags.html). The role's trust policy must not allow `sts:TagSession`. If other session tags are needed, it must explicitly deny requests that contain either of these two tag keys, including tags carried over from an earlier session.

This stack creates no such role, so it cannot enforce or test this. The project that creates the role must test it.

## Reconnecting a fresh checkout

Use this when the state is already in S3, including for step 6. It must not migrate anything.

1. Prepare a fresh clone, `terraform.tfvars` and the shell values as in [step 1](#1-prepare-an-isolated-checkout).
2. Copy the templates:

   ```bash
   cp backend.tf.example backend.tf
   cp backend.tfbackend.example backend.tfbackend
   ```

3. Fill in `backend.tfbackend` by hand from the approved record. Do not copy it from another checkout, because that would repeat any mistake in it.
4. Connect and check:

   ```bash
   default_workspace && terraform init -input=false -lockfile=readonly -backend-config=backend.tfbackend &&
     check_backend "$KEY" && terraform state list || stop "reconnect"
   ```

`init` must not mention copying or migrating state, and the list must show the expected bootstrap resources. With `-input=false`, `init` fails instead of asking about a migration. That means the folder is not clean. If the list is empty, the account, bucket or key is wrong. **Never apply from an empty state**, because Terraform would try to create the bucket again.

## Interrupted migration

An error during step 5 can leave the state copied, not copied or unclear. A copied state does not mean that the original checkout finished switching its backend, so never continue work in that checkout.

1. **Freeze writes.** Stop every Terraform run for this stack. Do not retry `init`, and do not use `-force-copy`, `-reconfigure`, `state push` or `force-unlock`.
2. **Preserve the interrupted checkout.** Leave it unchanged, including `.terraform/`. Copy its `terraform.tfstate`, backup and any `errored.tfstate` to `RECOVERY_DIR` under new names. Keep every recovery copy until steps 6 to 10 have passed.
3. **Read the remote side.** From another shell with the check commands loaded, run:

   ```bash
   check_recovery && echo "recovery copy verified" || stop "recovery copy"
   key_state "$KEY"
   key_state "$KEY.tflock"
   ```

4. **Choose one outcome.** Use only the exact results in this table:

| State key | Lock key | Outcome |
| --- | --- | --- |
| `unused` | `unused` or `released` | Nothing was copied. [Rebuild and retry](#nothing-was-copied). |
| `current <version-id>` | `unused` or `released` | Something was copied. [Compare it](#state-was-copied). |
| Anything else | Any | **Unresolved.** Keep the freeze. |
| Any | Anything else | **Unresolved.** Keep the freeze. |

`released` means that the newest entry is a delete marker. This is normal for a lock key after use, and never acceptable for the state key. `unresolved` also covers a failed or incomplete listing.

For an unresolved result, preserve everything and let the Owner decide which copy is authoritative after comparing both with the real resources. A higher serial does not prove which copy is correct. If a lock remains, confirm that its process has ended and that the lock ID matches. Removing it needs separate authorization. Do not delete the bucket or any object version.

### Nothing was copied

Rebuild a clean local-first checkout from the recovery copy. Do not reuse the interrupted one.

1. Prepare a fresh clone at the same commit, with the same Terraform version, as in [step 1](#1-prepare-an-isolated-checkout). Keep the checked-in `backend.tf`.
2. Restore the local state and confirm that it matches AWS:

   ```bash
   [ ! -e terraform.tfstate ] && check_recovery &&
     cp "$RECOVERY_DIR/pre-migration.tfstate" terraform.tfstate && chmod 600 terraform.tfstate &&
     compare_state "$RECOVERY_DIR/pre-migration.tfstate" terraform.tfstate &&
     terraform init -input=false -lockfile=readonly && default_workspace &&
     terraform plan -detailed-exitcode || stop "local rebuild"
   ```

3. Fix the cause of the interruption and request explicit authorization for one retry.
4. Continue from step 5, which checks both keys again. Do not repeat step 4, because the original recovery copy stays in use.

### State was copied

1. Compare the current remote version with the recovery copy:

   ```bash
   STATE_VERSION=$(current_version "$KEY") &&
     verify_version "$STATE_VERSION" "$RECOVERY_DIR/interrupted-remote.tfstate" || stop "copied state"
   ```

2. If the result is not `match`, the outcome is **unresolved**. Follow the rules above.
3. If it is `match`, do not migrate again. Prepare **two** fresh clones by [reconnecting](#reconnecting-a-fresh-checkout), without `-migrate-state`.
4. Run steps 6 to 10 with those two clones. Use both for the lock test in step 7. The interrupted checkout stays preserved and unused.

## Restoring the bootstrap state

Restoring the bootstrap key uses the copy method from step 9, but it changes authoritative state. It needs a freeze, a preserved copy of the current version and its own authorization. The drill commands reject the bootstrap key on purpose.

## Changing the state key

Changing `project` or `environment` changes the tags and the generated `bootstrap_backend_config` output. It does **not** change the backend of an initialized folder, which keeps using the key it was initialized with.

A different key needs a reviewed change with its own authorization:

1. Verify the current state. Take a new recovery copy with `terraform state pull` in a new `RECOVERY_DIR`, and record its checksum as in step 4.
2. Set `KEY` to the new key and confirm that it is unused, as in step 3.
3. Update `key` in `backend.tfbackend`, then run `init` with `-migrate-state` after the same checks as in step 5.
4. Repeat steps 6 to 10 for the new key. The object at the old key stays in place until its removal is authorized.

Do not use `init -reconfigure` for this. It switches the backend without copying state.

## Check commands

The procedures use these commands. They read state and object listings, and print only results and version IDs, never state contents. Paste this block once in step 1. It writes two files to `RECOVERY_DIR`:

```bash
cat > "$RECOVERY_DIR/state_checks.py" <<'EOF'
"""Checks for the bootstrap runbook. Never prints state contents."""
import json
import sys
from decimal import Decimal

# Verified .terraform/terraform.tfstate formats: version -> (file fields, backend fields).
BACKEND_FORMATS = {
    3: ({"version", "terraform_version", "backend"}, {"type", "config", "hash"}),
}


def reject(value):
    raise ValueError


def unique(pairs):
    if len({name for name, _ in pairs}) != len(pairs):
        raise ValueError
    return dict(pairs)


def load(text):
    # Decimal keeps every digit. The default float type would round.
    return json.loads(text, parse_float=Decimal, parse_constant=reject, object_pairs_hook=unique)


def integer(value):
    # Excludes Boolean values, strings and numbers written with a fraction or exponent.
    return type(value) is int and 0 <= value < 2**64


def typed(value):
    # Python treats True and 1 as equal, so mark Boolean values.
    if isinstance(value, bool):
        return ("bool", value)
    if isinstance(value, dict):
        return {key: typed(item) for key, item in value.items()}
    if isinstance(value, list):
        return [typed(item) for item in value]
    return value


def read_state(path):
    with open(path, encoding="utf-8") as file:
        state = load(file.read())
    valid = (
        isinstance(state["lineage"], str) and state["lineage"]
        and integer(state["serial"])
        and isinstance(state["outputs"], dict)
        and isinstance(state["resources"], list) and state["resources"]
    )
    if not valid:
        raise ValueError
    return state


def compare(expected_path, actual_path):
    expected, actual = read_state(expected_path), read_state(actual_path)
    passed = True
    for name in ("lineage", "outputs", "resources"):
        same = typed(expected[name]) == typed(actual[name])
        print(f"{name}: {'same' if same else 'different'}")
        passed = passed and same
    order = "same" if actual["serial"] == expected["serial"] else "higher"
    if actual["serial"] < expected["serial"]:
        order, passed = "lower", False
    print(f"serial: {order}")
    print("match" if passed else "mismatch")
    return passed


def key(name):
    listing = load(sys.stdin.read())
    if set(listing) != {"Versions", "DeleteMarkers", "NextToken", "IsTruncated"}:
        raise ValueError
    if listing["NextToken"] is not None or listing["IsTruncated"] not in (None, False):
        raise ValueError
    # The listing is by prefix, so keep only the exact key.
    versions = [item for item in listing["Versions"] or [] if item["Key"] == name]
    markers = [item for item in listing["DeleteMarkers"] or [] if item["Key"] == name]
    if not versions and not markers:
        print("unused")
        return True
    latest = [item for item in versions + markers if item["IsLatest"] is True]
    if len(latest) == 1 and latest[0] in markers:
        print("released")
        return True
    if len(latest) != 1 or markers or latest[0]["VersionId"] in (None, "", "null"):
        raise ValueError
    print("current", latest[0]["VersionId"])
    return True


def empty(value):
    if isinstance(value, dict):
        return all(empty(item) for item in value.values())
    return value is None or value is False or value == "" or value == []


def backend(path, bucket, name, region, account):
    with open(path, encoding="utf-8") as file:
        metadata = load(file.read())
    version = metadata.get("version")
    if not integer(version) or version not in BACKEND_FORMATS:
        print("backend: unsupported metadata version")
        return False
    file_fields, backend_fields = BACKEND_FORMATS[version]
    settings = metadata["backend"]
    if set(metadata) != file_fields or set(settings) != backend_fields:
        raise ValueError
    if not isinstance(settings["config"], dict) or not integer(settings["hash"]):
        raise ValueError
    expected = {
        "bucket": bucket, "key": name, "region": region,
        "encrypt": True, "use_lockfile": True, "allowed_account_ids": [account],
    }
    config = settings["config"]
    wrong = [item for item in expected if typed(config.get(item)) != typed(expected[item])]
    wrong += [item for item in config if item not in expected and not empty(config[item])]
    if settings["type"] != "s3" or not all((bucket, name, region, account)) or wrong:
        print("backend: mismatch", *sorted(wrong))
        return False
    print("backend: match")
    return True


try:
    ok = {"compare": compare, "key": key, "backend": backend}[sys.argv[1]](*sys.argv[2:])
except Exception:
    # Do not show the cause, because it could contain state contents.
    print("unresolved")
    ok = False
sys.exit(0 if ok else 1)
EOF
cat > "$RECOVERY_DIR/state_checks.sh" <<'EOF'
stop() { echo "STOP: $1 failed. Do not continue." >&2; return 1; }
state_check() { python3 -I "$RECOVERY_DIR/state_checks.py" "$@"; }

# Prints unused, released, "current <version-id>" or unresolved for one exact key.
key_state() {
  local listing
  if [ -z "$1" ] || [ -z "$BUCKET" ] || [ -z "$ACCOUNT_ID" ] ||
    ! listing=$(aws s3api list-object-versions --bucket "$BUCKET" --prefix "$1" \
      --expected-bucket-owner "$ACCOUNT_ID" --output json \
      --query '{Versions: Versions[].{Key: Key, VersionId: VersionId, IsLatest: IsLatest}, DeleteMarkers: DeleteMarkers[].{Key: Key, VersionId: VersionId, IsLatest: IsLatest}, NextToken: NextToken, IsTruncated: IsTruncated}'); then
    echo unresolved
    return 1
  fi
  printf '%s' "$listing" | state_check key "$1"
}
key_unused() { [ "$(key_state "$1")" = unused ]; }
lock_free() { case "$(key_state "$1.tflock")" in unused | released) ;; *) return 1 ;; esac; }
current_version() {
  local result
  result=$(key_state "$1") || return 1
  case "$result" in "current "*) echo "${result#current }" ;; *) return 1 ;; esac
}

# Run this before init, because init can write to S3 when TF_WORKSPACE is set.
default_workspace() {
  ! env | grep -qE '^TF_(WORKSPACE|DATA_DIR|CLI_ARGS[A-Za-z_]*)=.' && [ "$(terraform workspace show)" = default ]
}
# Reads the settings that terraform init stored, and needs the default workspace.
check_backend() {
  default_workspace && state_check backend .terraform/terraform.tfstate "$BUCKET" "$1" "$REGION" "$ACCOUNT_ID"
}
drill_ready() {
  case "$DRILL_KEY" in platform/shared/restore-drill-?*/terraform.tfstate) ;; *) return 1 ;; esac
  [ -n "$KEY" ] && [ "$DRILL_KEY" != "$KEY" ] && check_backend "$DRILL_KEY"
}

check_recovery() { sha256sum --check --status "$RECOVERY_DIR/pre-migration.sha256"; }
compare_state() { state_check compare "$1" "$2"; }
# Each retrieval needs a new file name, so an old file cannot be compared by mistake.
verify_remote() {
  check_recovery && check_backend "$KEY" && [ ! -e "$1" ] && terraform state pull > "$1" &&
    compare_state "$RECOVERY_DIR/pre-migration.tfstate" "$1"
}
verify_version() {
  check_recovery && [ -n "$1" ] && [ ! -e "$2" ] &&
    aws s3api get-object --bucket "$BUCKET" --key "$KEY" --version-id "$1" \
      --expected-bucket-owner "$ACCOUNT_ID" "$2" > /dev/null &&
    compare_state "$RECOVERY_DIR/pre-migration.tfstate" "$2"
}
EOF
```

### Backend metadata format

`check_backend` reads `.terraform/terraform.tfstate`, an internal Terraform file. It accepts only format version `3` with the exact fields that Terraform 1.17.3 writes for an S3 backend. A missing or unknown version, an unexpected or missing field, or an extra backend setting stops the procedure.

If a later Terraform release changes the format, do not bypass or loosen the check. Add support through a reviewed change:

1. Read the format in the source code of that exact Terraform release.
2. Run `init` with that release against a local stand-in for S3, and compare the file it writes.
3. Add the new version and its exact fields to `BACKEND_FORMATS`. Keep the entry for each version still in use. If the meaning of the settings changed, update `backend` as well.
4. Add the new format to the [runbook tests](tests/runbook/test_runbook.py), and keep the tests that reject missing and unknown versions. Record the evidence in the [adoption record](../../../docs/adoption.md#test-evidence).

After a failed retrieval, use a new file name for the next authorized attempt and keep the earlier file.
