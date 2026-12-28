# Bootstrap

Creates the shared base of the platform: the S3 bucket for Terraform state, a private bucket for saved plans, a policy that separates secrets by project, a role that forwards alerts, and, once the [repository is set](#github-access), the GitHub OIDC provider and pipeline roles. The decisions are in [ADR 0002](../../../docs/decisions/0002-state-and-bootstrap.md) and [ADR 0004](../../../docs/decisions/0004-identity-and-secrets.md).

**Status:** the bootstrap procedure, the environments and the pipeline roles were completed in AWS on 2026-12-27. The [evidence](../../../docs/evidence/issue-13.md#aws-bootstrap-evidence) lists the results. The first release, `v0.1.0`, [followed](../../../docs/evidence/issue-13.md#first-release-evidence) on the same day.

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

The release pipeline expects the defaults of `aws_region`, `project`, `environment` and both bucket prefixes. To change one, also change [`pipeline.py`](../pipeline.py), the workflows and the [audit stack](../audit/) in the same reviewed change.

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
| `pipeline_state_keys` | State key of each stack that the pipeline deploys |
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
| Role policies | The plan role reads both pipeline stacks, holds the state lock, stores plans and private logs, and sends messages. The audit role changes only the audit stack, and the deploy role only the release record. Neither can delete a state file, the trail, a bucket, the topic, an alert rule or the release record. The audit role can remove some settings of the log bucket, such as its [lifecycle](https://docs.aws.amazon.com/AmazonS3/latest/API/API_DeleteBucketLifecycle.html) and its [public access block](https://docs.aws.amazon.com/AmazonS3/latest/API/API_DeletePublicAccessBlock.html), because AWS uses the same permission to set and to remove them. All three can list object names in the state bucket, but read only the state of their own stacks. | Complete policies mock-tested |
| Permission boundaries | One for each role. It explicitly denies services and storage outside the role's scope, and selected actions inside it, such as changes to the state bucket and deletion of object versions. Any other action without an allow is [denied implicitly](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html#access_policies_boundaries-eval-logic). A resource policy in the same account that grants directly to a role session can override an implicit denial. No bucket policy here does that. Only the audit role can change the log bucket settings, and no role can read log files. | Complete policies mock-tested |
| Alert forwarder role | Trusted only for the forwarding rules of the audit stack, and can only send events to the event bus of the home Region | Complete policies mock-tested |
| Secrets policy | A role reads only `<project>/<environment>/` secrets that match its own tags | Policy mock-tested |
| Default tags | Applies the platform tags | Tag values mock-tested, provider setting inspected |

The table shows the offline tests. The [evidence](../../../docs/evidence/issue-13.md#aws-bootstrap-evidence) lists which controls were also checked in AWS. The tests for [state](tests/bootstrap.tftest.hcl), [plans](tests/plan_storage.tftest.hcl) and [identity](tests/identity.tftest.hcl) use a mock provider and show what the configuration requests, not how AWS responds.

The [runbook tests](tests/runbook/test_runbook.py) run the guide's state comparison, backend metadata, key status, recovery, migration, lock test, restore drill and access check commands. They use synthetic state and [stand-ins](tests/runbook/fake_cli.py) for `aws` and `terraform`. A change to a tested command block needs a matching test. Run them as described in [checks](../README.md#checks).

The two deletion settings act only within Terraform. Removing the resource from the configuration also removes `prevent_destroy`, and neither setting stops a person or role with enough AWS permissions from deleting objects, versions or an empty bucket. The pipeline roles have no such permission for the state bucket. The Owner's access does.

## Backend lifecycle

The repository always keeps the local-first [`backend.tf`](backend.tf), so any new account can start from it. The S3 backend is enabled only in an isolated checkout that the Owner uses for live work.

| Situation | Backend | Procedure |
| --- | --- | --- |
| New account, no state bucket | Checked-in `backend.tf`, local state | Steps [1](#1-prepare-an-isolated-checkout) to [3](#3-wait-and-check-the-bucket) |
| Bucket created, state still local | S3 template with `-migrate-state`, once | Steps [4](#4-protect-the-recovery-copy) to [10](#10-final-plan-and-cleanup) |
| State already in S3, fresh checkout | S3 template, without migration | [Reconnecting a fresh checkout](#reconnecting-a-fresh-checkout) |

In a live checkout, `backend.tf` shows as modified because the template replaces it. Never stage or commit that change, `backend.tfbackend` or `terraform.tfvars`.

## Bootstrap procedure

Only the repository owner performs these steps, in the approved AWS bootstrap phase. They were run once, on 2026-12-27, and parts of this guide were corrected afterwards. The [evidence](../../../docs/evidence/issue-13.md#corrections-to-the-guide) shows how each corrected part was tested. Creating the bucket, migrating state, writing drill objects and deleting recovery copies each need separate authorization.

Before starting, confirm that the account has the advanced AWS features. Accounts from the [new sign-up experience](https://docs.aws.amazon.com/accounts/latest/reference/supported-services-sign-up-new.html) support no multi-Region or cross-Region features, which the audit trail and the alerts need. Also confirm the new account, Region, budget alert and [temporary AWS access](#temporary-aws-access). Also confirm that the Owner has reassessed the [accepted scan findings](../../../docs/adoption.md#accepted-scan-findings) on encryption keys and access logging. Use the same Terraform version throughout. The commands need the AWS CLI and Python 3.

State can contain sensitive values. Do not print it, share it or paste it into an issue.

**Stop at the first failure.** If a command fails or prints `STOP`, `unresolved`, `unsupported` or `mismatch`, do not continue, retry or repair anything until the cause is known. Use Bash, and leave `TF_WORKSPACE`, `TF_DATA_DIR` and every `TF_CLI_ARGS` variable unset.

### Temporary AWS access

Use only temporary credentials that the Owner has approved, and never an access key. The Owner keeps the procedure in a private record. Work in a separate terminal, close AI tools first, and end the session when the work is done.

### 1. Prepare an isolated checkout

The checkout will hold state. Set the file permissions before creating anything, so that other users cannot read the files:

```bash
umask 077
```

In the same shell, make a fresh clone for live work only and go to `infra/terraform/bootstrap`. This command must print nothing:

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

Review the account, both bucket names and every resource. Leave `github_repository` unset at this step, so the plan contains no OIDC provider or pipeline role. The only role it creates forwards alerts. After approval, apply that exact plan:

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

After separate authorization, stop all other work on this stack. Generate the settings:

```bash
terraform output -raw bootstrap_backend_config > backend.tfbackend
```

Then enable the backend and migrate. The first two lines check the recovery copy, the workspace and both keys again, and compare the settings with the approved bucket, key, Region and account:

```bash
check_recovery && default_workspace && key_unused "$KEY" && lock_free "$KEY" &&
  check_settings backend.tfbackend &&
  cp backend.tf.example backend.tf &&
  terraform init -lockfile=readonly -migrate-state -backend-config=backend.tfbackend &&
  check_backend "$KEY" || stop "migration"
```

Read the prompt before answering. It must describe copying the local state to the new, empty `s3` backend. If it mentions existing remote state or another location, answer `no` and stop. Do not use `-force-copy`, which skips the prompts. If anything fails, follow [interrupted migration](#interrupted-migration).

### 6. Verify the remote state independently

A successful `init` or an unchanged plan does not show which object supplied the state. Read it from a second fresh clone, prepared as in [reconnecting a fresh checkout](#reconnecting-a-fresh-checkout).

Keep all other work on this stack stopped until this step has passed. From the second clone, download the only version of the state, and compare it with the recovery copy, with the state that Terraform reads, and with AWS:

```bash
STATE_VERSION=$(current_version "$KEY" single) &&
  verify_migration "$STATE_VERSION" "$RECOVERY_DIR/remote.tfstate" &&
  terraform plan -detailed-exitcode &&
  [ "$(current_version "$KEY" single)" = "$STATE_VERSION" ] &&
  save_baseline "$RECOVERY_DIR/remote.tfstate" &&
  echo "verified version: $STATE_VERSION" || stop "remote state verification"
```

`verify_migration` compares only after the recovery checksum, the backend settings, the default workspace and both downloads have passed. Both results must be `match`. In the first one:

| Value | Required result |
| --- | --- |
| Managed resources and outputs | Identical. Numbers are compared exactly, and `true` is not the same as `1`. |
| Lineage and serial | The lineage can be new, and only then can the serial be lower. On 2026-12-27, Terraform 1.17.3 stored the migrated state with a new lineage and serial `1`. OpenTofu has a [report of the same effect](https://github.com/opentofu/opentofu/issues/4931). |

A new lineage is acceptable only here: step 5 has just shown that the key was never used, S3 holds exactly one version, and the plan shows that the state agrees with AWS. More than one version stops the check. The verified state then becomes the **baseline**. Every later comparison requires the same lineage and a serial that is not lower. The original recovery copy stays unchanged.

Record the version ID. Any other result means that migration is not verified. Follow [interrupted migration](#interrupted-migration).

### 7. Verify locking

Use two checkouts that are connected to the remote state. The test starts a plan in each, one second apart. A plan holds the lock while it runs and changes no resources:

```bash
FIRST="<first-clone>/infra/terraform/bootstrap"
SECOND="<second-clone>/infra/terraform/bootstrap"
```

From the second checkout:

```bash
verify_lock "$FIRST" "$SECOND" && lock_free "$KEY" &&
  terraform plan -lock-timeout=0s -detailed-exitcode &&
  echo "locking works" || stop "lock test"
```

`verify_lock` first checks that both checkouts use the approved backend and that the lock is free. The result must be `acquired locked`: one plan got the lock, and S3 refused the other because the lock file of this state existed. Which one wins does not matter. The last plan shows that the lock was released.

`acquired acquired` is inconclusive, because the first plan may have finished too early. After any result other than `acquired locked`, stop, and do not use the backend until the test has passed. Do not use `force-unlock` in this test.

`terraform console` cannot hold the lock for this test. Its [documentation](https://developer.hashicorp.com/terraform/cli/commands/console) says that it does, but the [1.17.3 source](https://github.com/hashicorp/terraform/blob/v1.17.3/internal/command/arguments/console.go) never turns locking on for this command, and a plan succeeded while a console was open.

### 8. Verify that the bootstrap state is recoverable

This step only reads the bootstrap state. It downloads the version recorded in step 6 and compares it with the baseline:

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

The Owner does this once, after the state is in S3 and the [restore drill](#9-run-an-isolated-restore-drill) has passed. Afterwards the [release workflow](../../../.github/workflows/release.yml) deploys the other stacks, and the Owner only approves.

The order is: protected environments, roles, `audit`, a check that log files arrive, then `platform`. The workflow enforces the last three.

### Create and protect the environments

Do this **before** any AWS trust exists. AWS sees only the name of the environment, not the branch or tag, so these rules decide who can use a role. A workflow that names a missing environment [creates it without protection](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments).

| Environment | Allowed branches and tags | Required reviewer |
| --- | --- | --- |
| `platform-plan` | Branch `dev`, for the scheduled drift check, and tags `v*` | None |
| `platform-audit` | Tags `v*` | Owner |
| `platform-deploy` | Tags `v*` | Owner |

Create the environments with the [GitHub API](https://docs.github.com/en/rest/deployments/environments):

```bash
REPO="<owner>/<repository>"
OWNER_ID=$(gh api "repos/$REPO" --jq .owner.id)
RULES='"deployment_branch_policy": {"protected_branches": false, "custom_branch_policies": true}'
REVIEW="\"prevent_self_review\": false, \"reviewers\": [{\"type\": \"User\", \"id\": $OWNER_ID}]"
echo "{$RULES}" | gh api --method PUT "repos/$REPO/environments/platform-plan" --input -
echo "{$REVIEW, $RULES}" | gh api --method PUT "repos/$REPO/environments/platform-audit" --input -
echo "{$REVIEW, $RULES}" | gh api --method PUT "repos/$REPO/environments/platform-deploy" --input -
```

Add the [branch and tag rules](https://docs.github.com/en/rest/deployments/branch-policies):

```bash
for NAME in platform-plan platform-audit platform-deploy; do
  gh api --method POST "repos/$REPO/environments/$NAME/deployment-branch-policies" -f name='v*' -f type=tag
done
gh api --method POST "repos/$REPO/environments/platform-plan/deployment-branch-policies" -f name=dev -f type=branch
```

Then open each environment in the repository settings and turn off **Allow administrators to bypass configured protection rules**. Turn on [immutable releases](https://docs.github.com/en/rest/repos/repos#enable-immutable-releases) for the repository:

```bash
gh api --method PUT "repos/$REPO/immutable-releases"
```

Read everything back and compare it with the table. The bypass must be `false` for each environment, and immutable releases `true`:

```bash
for NAME in platform-plan platform-audit platform-deploy; do
  gh api "repos/$REPO/environments/$NAME" --jq '"\(.name): bypass \(.can_admins_bypass), reviewers \([.protection_rules[]? | select(.type == "required_reviewers") | .reviewers[].reviewer.login])"'
  gh api "repos/$REPO/environments/$NAME/deployment-branch-policies" --jq '.branch_policies[] | "  \(.type): \(.name)"'
done
gh api "repos/$REPO/immutable-releases" --jq '"immutable releases: \(.enabled)"'
```

### Store the private values

The account ID comes from the shell value of [step 1](#1-prepare-an-isolated-checkout). The last command asks for the address that receives alerts and plans, so it does not appear in the shell history. It can be any private mailbox that the Owner reads daily:

```bash
for NAME in platform-plan platform-audit platform-deploy; do
  printf '%s' "$ACCOUNT_ID" | gh secret set AWS_ACCOUNT_ID --repo "$REPO" --env "$NAME"
done
gh secret set ALERT_EMAIL --repo "$REPO" --env platform-plan
```

### Create the roles

1. Read the immutable IDs of the repository. They are public and are not credentials:

   ```bash
   gh api "repos/$REPO" --jq '{owner_id: .owner.id, repository_id: .id}'
   ```

2. In a [reconnected checkout](#reconnecting-a-fresh-checkout), add the repository to `terraform.tfvars`:

   ```hcl
   github_repository = {
     owner         = "<owner>"
     owner_id      = "<owner-id>"
     name          = "<repository>"
     repository_id = "<repository-id>"
   }
   ```

3. Create, review and apply a saved plan as in [step 2](#2-create-the-bucket-with-local-state). It must add one OIDC provider, three boundary policies, three roles and three role policies, and change nothing else. This changes the state, so the baseline of step 6 no longer matches it.

Each role accepts only this [subject](../../../docs/security.md#identity-and-access), where `<environment>` is one of the three names above:

```text
repo:<owner>@<owner-id>/<repository>@<repository-id>:environment:<environment>
```

A wrong value stops the sign-in and gives no access. The first job that uses a role confirms its subject. In this account, all three roles were [confirmed](../../../docs/evidence/issue-13.md#first-release-evidence) by the first release.

### Check denied access

Confirm that access is denied where it should be. The [IAM policy simulator](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_testing-policies.html) tests the policy and the [boundary](https://docs.aws.amazon.com/IAM/latest/APIReference/API_SimulatePrincipalPolicy.html) of a role without signing in as the role, and changes nothing.

- The plan role cannot change a resource.
- The deploy role cannot use CloudTrail, EventBridge, SNS or IAM, or change a bucket.
- The audit role cannot stop the trail, read or delete a log file, change IAM, or change the state and plan buckets.
- No role can read the bootstrap state or a secret, or delete a version of a state.

`explicitDeny` comes from the boundary and also holds if a bucket policy grants access. The one `implicitDeny` means that no policy allows the action.


The first four actions must be allowed. They show that the simulator reads the right roles:

```bash
TRAIL="arn:aws:cloudtrail:$REGION:$ACCOUNT_ID:trail/vora-platform-audit"
TOPIC="arn:aws:sns:$REGION:$ACCOUNT_ID:vora-platform-alerts"
RULE="arn:aws:events:$REGION:$ACCOUNT_ID:rule/vora-platform-security-events"
RELEASE="arn:aws:ssm:$REGION:$ACCOUNT_ID:parameter/vora/platform/release"
ROLE="arn:aws:iam::$ACCOUNT_ID:role/vora-platform-plan"
SECRET="arn:aws:secretsmanager:$REGION:$ACCOUNT_ID:secret:platform/shared/test-AbCdEf"
STATES="arn:aws:s3:::$BUCKET"
PLANS="arn:aws:s3:::vora-terraform-plans-$ACCOUNT_ID-$REGION-an"
LOGS="arn:aws:s3:::vora-audit-logs-$ACCOUNT_ID-$REGION-an"
check_access 36 <<EOF && echo "access checks passed" || stop "access checks"
allowed plan $STATES/platform/shared/platform/terraform.tfstate s3:GetObject
allowed plan $TRAIL cloudtrail:GetTrailStatus
allowed audit $TRAIL cloudtrail:UpdateTrail
allowed deploy $RELEASE ssm:PutParameter
explicitDeny plan $RELEASE ssm:PutParameter
explicitDeny plan $TRAIL cloudtrail:UpdateTrail cloudtrail:StopLogging
explicitDeny plan $TOPIC sns:SetTopicAttributes
implicitDeny plan $STATES/platform/shared/platform/terraform.tfstate s3:PutObject
explicitDeny plan $ROLE iam:CreateRole
explicitDeny deploy $TRAIL cloudtrail:UpdateTrail cloudtrail:StopLogging
explicitDeny deploy $RULE events:PutRule
explicitDeny deploy $TOPIC sns:Publish
explicitDeny deploy $ROLE iam:PutRolePolicy
explicitDeny deploy $STATES s3:PutBucketPolicy
explicitDeny deploy $PLANS s3:PutBucketPolicy
explicitDeny deploy $LOGS s3:PutBucketPolicy
explicitDeny audit $TRAIL cloudtrail:StopLogging cloudtrail:DeleteTrail
explicitDeny audit $LOGS/AWSLogs/test s3:GetObject s3:DeleteObject
explicitDeny audit $ROLE iam:PutRolePolicy
explicitDeny audit $STATES s3:PutBucketPolicy
explicitDeny audit $PLANS s3:PutBucketPolicy
explicitDeny audit $LOGS s3:DeleteBucket
explicitDeny audit $TOPIC sns:DeleteTopic
explicitDeny plan $STATES/$KEY s3:GetObject
explicitDeny plan $SECRET secretsmanager:GetSecretValue
explicitDeny audit $STATES/$KEY s3:GetObject
explicitDeny audit $SECRET secretsmanager:GetSecretValue
explicitDeny deploy $STATES/$KEY s3:GetObject
explicitDeny deploy $SECRET secretsmanager:GetSecretValue
explicitDeny plan $STATES/platform/shared/platform/terraform.tfstate s3:DeleteObjectVersion
explicitDeny audit $STATES/platform/shared/audit/terraform.tfstate s3:DeleteObjectVersion
explicitDeny deploy $STATES/platform/shared/platform/terraform.tfstate s3:DeleteObjectVersion
EOF
```

It must end with `checks: 36 of 36, failed: 0`. The simulator does not test the trust policy or the GitHub rules. The trust policy limits each role to one environment, so compare its subject with the one [above](#create-the-roles). The branch and tag rules of that [environment](#create-and-protect-the-environments) then decide which jobs can use it:

```bash
for ROLE_NAME in plan audit deploy; do
  aws iam get-role --role-name "vora-platform-$ROLE_NAME" --query 'Role.AssumeRolePolicyDocument.Statement[].Condition' --output json
done
```

### Deploy the first release

Start with a `v0.y.z` release, as described in [early releases](../../../docs/architecture.md#early-releases).

1. Merge the reviewed release pull request from `dev` to `main`, and publish a stable release from `main`. This starts the workflow.
2. The run shows that `platform-audit` waits for approval. The alert topic does not exist yet, so no message from the pipeline announces this first approval. The page of the run shows where the plan is stored. [Read it there](#approve-a-plan), then approve.
3. AWS sends a message to the alert address. **Open its link while the audit check is running**, which waits up to 20 minutes. If the check has already failed, open the link, then use **Re-run failed jobs**. The link is valid for [two days](https://docs.aws.amazon.com/sns/latest/api/API_Subscribe.html). After that, AWS [removes the unconfirmed address](https://docs.aws.amazon.com/sns/latest/dg/sns-delete-subscription-topic.html). Re-run **all** jobs, and approve the new plan that adds it again.
4. When log files arrive and the address is confirmed, the workflow plans `platform` and sends a message with the plan. **Before approving it, test the alerts** while the run waits. With [temporary AWS access](#temporary-aws-access), create and delete an empty IAM group without permissions:

   ```bash
   aws iam create-group --group-name vora-alert-test
   aws iam delete-group --group-name vora-alert-test
   ```

   This must cause two alerts. If they do not arrive, reject the plan and find the cause.
5. [Read the plan and approve](#approve-a-plan). If no message arrived, the same section shows where to find the plan.
6. The run shows the result, and a last message reports it.

If a run stops halfway, see [interrupted releases](#recover-an-interrupted-release). Record the result of every run, also of a rejected or failed one, in the [evidence](../../../docs/evidence/issue-13.md#aws-bootstrap-evidence).

### Approve a plan

The message to the Owner contains the full plan unless it is too long, and the run waits. There are three steps:

1. Read the plan in the message.
2. Open the run from the message.
3. Check that the waiting job shows the same **plan code** as the message, for example `Apply platform, plan 1a2b3c4d-1`. Then approve or reject.

The code is the start of the plan's SHA-256 digest and the number of the attempt. The pipeline sets it in both places. If the codes differ, the plan was created again and the message is out of date. A partial re-run that uses the same plan keeps its code. The pipeline itself makes sure that only the plan with that digest is applied.

The code does not prove that the message is genuine, because the code is public. Read the stored file instead of the message for every `audit` plan, and for any plan that you did not expect. If the alert topic has more than one subscription, the message does not contain the plan. Find the cause before you approve.

A message can hold about 100 KB. For a longer plan the message contains only the code and the place of the plan, and the first approval has no message. A message can also fail to arrive. If you have no message with the code of the waiting job, open the file in the plan bucket. On the page of the run, the summary of the plan job with the same code names its key and version. With [temporary AWS access](#temporary-aws-access):

```bash
aws s3api get-object --bucket "<plan-bucket>" --key "<key>" --version-id="<version>" "$HOME/plan.txt"
```

Delete the local copy after reading, because a plan contains private values.

### Later releases

Publish a release, read the plan and [approve](#approve-a-plan). A stack without changes needs no approval. The release record changes with every release, so `platform` always asks once.

| Situation | Action |
| --- | --- |
| The state changed after the plan | Terraform refuses the plan and changes nothing. Re-run **all** jobs to create a new plan. |
| A plan waited longer than `plan_retention_days` | S3 may have removed it, and then the apply job fails. Removal is [not immediate](https://docs.aws.amazon.com/AmazonS3/latest/userguide/lifecycle-expire-general-considerations.html), so an old plan can still be applied. Reject it if you no longer want it. |
| Several releases are published while one waits | Only the last run that joined the queue is kept, because [GitHub cancels the others](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency). Each run deploys the commit of its own tag. If the run that was kept lacks a change that you want, re-run or publish the right release. |
| An older release is re-run | It plans [its own older code](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/re-run-workflows-and-jobs), which can undo a newer release. Reject that plan unless a rollback is intended. |
| The pipeline needs a new permission | Change this stack and apply it by hand. The pipeline cannot change its own permissions. |
| The alert address changes, or an audit resource must be removed | The audit role cannot delete the trail, the bucket, the topic, a subscription or a rule, so the Owner makes this change by hand in a separately authorized step. |
| Drift is reported | Decide whether to correct AWS or to change the code and publish a release. |

### Recover an interrupted release

Nothing is rolled back, and what was already created stays. Find the cause first: the run names the job that failed and its private log in the plan bucket. Download the log like a [plan](#approve-a-plan), and delete it after reading.

| What the run or its log shows | Action |
| --- | --- |
| A job failed, with none of the problems below | Correct the cause. Re-run **all** jobs, so that a new plan covers only what is missing. **Re-run failed jobs** [keeps the results of the jobs that succeeded](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/re-run-workflows-and-jobs), so a `platform` plan could rely on an old `audit` check. Use it only to repeat the `audit` check right after you confirm the alert address. For a failed apply job it uses the old plan, which Terraform refuses after a change of the state. If the code is wrong, publish a patch release. |
| `Error acquiring the state lock` | An interrupted job may have left its lock. [Release it](#release-an-abandoned-lock). |
| A resource `is tainted, so must be replaced` | The resource exists, but a later step of its creation failed. Do not approve a plan that replaces it. The pipeline has no permission to delete most resources, so it could stop halfway again. [Keep it](#keep-a-resource-that-was-created-halfway). |
| A resource already exists | It was created, but the state was not saved. Stop. Do not delete the resource. Adding it to the state needs its own reviewed procedure. |

For the lock and the tainted resource, connect to the state of that stack. First confirm on GitHub that no release and no drift check is running or waiting. With [temporary AWS access](#temporary-aws-access), prepare a fresh clone and the shell values as in [step 1](#1-prepare-an-isolated-checkout), and check out the tag of the release. In `infra/terraform/bootstrap`:

```bash
STACK="audit" # or platform
STACK_KEY="platform/shared/$STACK/terraform.tfstate"
cd "../$STACK" && default_workspace &&
  terraform init -input=false -lockfile=readonly -backend-config="bucket=$BUCKET" \
    -backend-config="key=$STACK_KEY" -backend-config="region=$REGION" -backend-config="encrypt=true" \
    -backend-config="use_lockfile=true" -backend-config="allowed_account_ids=[\"$ACCOUNT_ID\"]" &&
  check_backend "$STACK_KEY" && echo "connected to $STACK" || stop "connect to the stack"
```

This also works when the first job stopped before it stored any state.

#### Release an abandoned lock

The error shows the ID of the lock and when it was created. Continue only if that is the time of the interrupted job. [`force-unlock`](https://developer.hashicorp.com/terraform/cli/commands/force-unlock) removes the lock with that ID and changes no resource:

```bash
terraform force-unlock "<lock-id>" && lock_free "$STACK_KEY" && echo "lock released" || stop "release the lock"
```

Then re-run **all** jobs.

#### Keep a resource that was created halfway

Some resources need several steps. For example, the AWS provider [creates the trail and then starts logging](https://github.com/hashicorp/terraform-provider-aws/blob/v6.75.0/internal/service/cloudtrail/trail.go#L319-L361), and it [writes the release record and then reads it](https://github.com/hashicorp/terraform-provider-aws/blob/v6.75.0/internal/service/ssm/parameter.go#L247-L296). If a later step fails, Terraform marks the resource as tainted and wants to replace it.

First look at the resource in AWS. Keep it only if it has the expected name and was created by the interrupted job, for example `/vora/platform/release` for the release record. Otherwise stop. [`untaint`](https://developer.hashicorp.com/terraform/cli/commands/untaint) removes only the mark. Use the address from the log, such as `aws_cloudtrail.audit` or `aws_ssm_parameter.release`:

```bash
terraform state list && terraform untaint "<address>" && lock_free "$STACK_KEY" && echo "mark removed" || stop "remove the mark"
```

Then re-run **all** jobs. The new plan shows every setting that is still missing or different, such as logging of the trail. It must not replace or destroy anything.

Delete the clone when the release has succeeded.

### Return to an earlier version

Terraform [does not roll back](https://developer.hashicorp.com/terraform/tutorials/cli/apply) a failed or unwanted change, and the pipeline does not try to. An automatic rollback would be a second change that nobody has read, made while the first problem is not yet understood. The [plan for failed changes](https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/ops_mit_deploy_risks_plan_for_unsucessful_changes.html) is:

| Situation | Action |
| --- | --- |
| The cause is known and small | **Fix forward.** Publish a patch release with the correction. This is the normal way, and the only one for the first release, because no earlier version exists. |
| The last change must be undone | Revert it in a pull request and publish the result as a new patch release. Its plan shows what the return changes. |
| There is no time for a new release | Re-run **all** jobs of the last good release, and read its plan with care. GitHub allows this for [30 days](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/re-run-workflows-and-jobs). Publish a matching release afterwards. |
| The plan of the return deletes or replaces something | Reject it, unless you decided on exactly that deletion. The pipeline can remove [some settings of the log bucket](#controls), but not the main resources. The Owner deletes those by hand in a separately authorized step. |
| A state file is damaged | Stop every release. S3 keeps the earlier versions. Restoring one needs a freeze, a copy of the current version and its own authorization, as for the [bootstrap state](#restoring-the-bootstrap-state). |

A release that only replaces code does not bring back deleted data.

## Adding a service to the pipeline

The pipeline deploys the `platform` stack automatically after approval. When that stack gains a service:

1. Add the exact actions and resources of the service to [`identity.tf`](identity.tf), and update the complete policies in the [identity tests](tests/identity.tftest.hcl). An S3 bucket also needs a change in `pipeline_storage`.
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

1. Compare the current remote version with the recovery copy. As in [step 6](#6-verify-the-remote-state-independently), only a new lineage and its serial may differ, and S3 must hold exactly one version:

   ```bash
   STATE_VERSION=$(current_version "$KEY" single) &&
     verify_copied "$STATE_VERSION" "$RECOVERY_DIR/interrupted-remote.tfstate" || stop "copied state"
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

The procedures use these commands. They read state, object listings and policy decisions, and print only results and version IDs, never state contents. Paste this block once in step 1. It writes two files to `RECOVERY_DIR`:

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


def compare(expected_path, actual_path, rule="later"):
    """Compare two states. The rules differ only in lineage and serial.

    later: same lineage, and a serial that is not lower
    same: same lineage and serial
    migrated: as "later", or a new lineage with any serial. Terraform can store
        this when it migrates into an empty key.
    """
    expected, actual = read_state(expected_path), read_state(actual_path)
    same = {name: typed(expected[name]) == typed(actual[name]) for name in ("lineage", "outputs", "resources")}
    for name, result in same.items():
        print(f"{name}: {'same' if result else 'different'}")
    new_lineage = rule == "migrated" and not same["lineage"]
    difference = actual["serial"] - expected["serial"]
    order = "same" if difference == 0 else "higher" if difference > 0 else "lower"
    print(f"serial: {order}")
    allowed = {"later": ("same", "higher"), "same": ("same",), "migrated": ("same", "higher")}[rule]
    passed = same["outputs"] and same["resources"] and (new_lineage or (same["lineage"] and order in allowed))
    print("match" if passed else "mismatch")
    return passed


def key(name, single=False):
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
    if single and len(versions) != 1:
        raise ValueError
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
    commands = {
        "compare": compare, "key": key, "backend": backend,
        "single": lambda name: key(name, single=True),
    }
    ok = commands[sys.argv[1]](*sys.argv[2:])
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
# With "single" as the second argument, more than one version is unresolved.
key_state() {
  local listing
  if [ -z "$1" ] || [ -z "$BUCKET" ] || [ -z "$ACCOUNT_ID" ] ||
    ! listing=$(aws s3api list-object-versions --bucket "$BUCKET" --prefix "$1" \
      --expected-bucket-owner "$ACCOUNT_ID" --output json \
      --query '{Versions: Versions[].{Key: Key, VersionId: VersionId, IsLatest: IsLatest}, DeleteMarkers: DeleteMarkers[].{Key: Key, VersionId: VersionId, IsLatest: IsLatest}, NextToken: NextToken, IsTruncated: IsTruncated}'); then
    echo unresolved
    return 1
  fi
  printf '%s' "$listing" | state_check "${2:-key}" "$1"
}
key_unused() { [ "$(key_state "$1")" = unused ]; }
lock_free() { case "$(key_state "$1.tflock")" in unused | released) ;; *) return 1 ;; esac; }
current_version() {
  local result
  result=$(key_state "$1" "$2") || return 1
  case "$result" in "current "*) echo "${result#current }" ;; *) return 1 ;; esac
}

# Run this before init, because init can write to S3 when TF_WORKSPACE is set.
default_workspace() {
  ! env | grep -qE '^TF_(WORKSPACE|DATA_DIR|CLI_ARGS[A-Za-z_]*)=.' && [ "$(terraform workspace show)" = default ]
}
# Compares a generated settings file with the approved values, byte for byte.
check_settings() {
  printf '%s\n' "bucket              = \"$BUCKET\"" "key                 = \"$KEY\"" \
    "region              = \"$REGION\"" "encrypt             = true" "use_lockfile        = true" \
    "allowed_account_ids = [\"$ACCOUNT_ID\"]" | cmp -s - "$1"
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
check_baseline() { sha256sum --check --status "$RECOVERY_DIR/baseline.sha256"; }
compare_state() { state_check compare "$1" "$2"; }
# Each retrieval needs a new file name, so an old file cannot be compared by mistake.
get_version() {
  [ -n "$1" ] && [ ! -e "$2" ] &&
    aws s3api get-object --bucket "$BUCKET" --key "$KEY" --version-id "$1" \
      --expected-bucket-owner "$ACCOUNT_ID" "$2" > /dev/null
}
# Compare the exact version just after migration with the recovery copy.
verify_copied() {
  check_recovery && get_version "$1" "$2" && state_check compare "$RECOVERY_DIR/pre-migration.tfstate" "$2" migrated
}
# Also shows that Terraform reads this same version.
verify_migration() {
  check_backend "$KEY" && verify_copied "$1" "$2" && [ ! -e "$2.pulled" ] && terraform state pull > "$2.pulled" &&
    state_check compare "$2" "$2.pulled" same
}
# Every later comparison uses the baseline.
save_baseline() {
  [ ! -e "$RECOVERY_DIR/baseline.tfstate" ] && cp "$1" "$RECOVERY_DIR/baseline.tfstate" &&
    chmod 400 "$RECOVERY_DIR/baseline.tfstate" &&
    sha256sum "$RECOVERY_DIR/baseline.tfstate" > "$RECOVERY_DIR/baseline.sha256" && check_baseline
}
verify_version() {
  check_baseline && get_version "$1" "$2" && compare_state "$RECOVERY_DIR/baseline.tfstate" "$2"
}

# Prints acquired, locked or failed. "locked" needs the S3 error for an existing lock file of this state.
lock_plan() {
  local output code=0
  output=$(cd "$1" && terraform plan -input=false -lock-timeout=0s -detailed-exitcode -no-color 2>&1) || code=$?
  case "$code:$output" in
    0:*) echo acquired ;;
    1:*"Error acquiring the state lock"*PreconditionFailed*" $BUCKET/$KEY"$'\n'*) echo locked ;;
    *) echo failed ;;
  esac
}
# Starts two plans one second apart, in two checkouts of the approved backend. Exactly one may get the lock.
verify_lock() {
  local results
  (cd "$1" && check_backend "$KEY") && (cd "$2" && check_backend "$KEY") &&
    [ "$(cd "$1" && pwd -P)" != "$(cd "$2" && pwd -P)" ] && lock_free "$KEY" || return 1
  results=$({ lock_plan "$1" & sleep 1; lock_plan "$2" & wait; } | sort | xargs)
  echo "$results"
  [ "$results" = "acquired locked" ]
}

# Reads the given number of checks as lines of "decision role resource action...",
# and compares each with the exact decision of the IAM policy simulator. A repeated check fails.
check_access() {
  local want role resource actions action got seen="|" checks=0 failed=0
  while read -r want role resource actions; do
    case "$want $role $resource $actions" in
      "allowed "*" arn:"*" "?* | "explicitDeny "*" arn:"*" "?* | "implicitDeny "*" arn:"*" "?*) ;;
      *) failed=$((failed + 1)); echo "wrong line: $want $role"; continue ;;
    esac
    for action in $actions; do
      case "$seen" in *"|$role $resource $action|"*)
        failed=$((failed + 1)); echo "repeated check: $role $action"; continue ;;
      esac
      seen="$seen$role $resource $action|"
      got=$(aws iam simulate-principal-policy --policy-source-arn "arn:aws:iam::$ACCOUNT_ID:role/vora-platform-$role" \
        --action-names "$action" --resource-arns "$resource" \
        --query 'EvaluationResults[0].EvalDecision' --output text < /dev/null) || got=error
      checks=$((checks + 1))
      [ "$got" = "$want" ] || { failed=$((failed + 1)); echo "wrong result: $role $action $got, expected $want"; }
    done
  done
  echo "checks: $checks of $1, failed: $failed"
  [ "$checks" -gt 0 ] && [ "$checks" = "$1" ] && [ "$failed" -eq 0 ]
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
