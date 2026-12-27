# Architecture

**Status: deployed as an early release.** The `bootstrap` stack runs in AWS [since 2026-12-27](evidence/issue-13.md#aws-bootstrap-evidence). The `audit` and `platform` stacks followed on the same day with [`v0.1.0`](evidence/issue-13.md#first-release-evidence), which also tested the release and drift workflows. The [CI workflow](#continuous-integration) runs on GitHub. Decisions and their approval status are in [decisions](decisions/README.md), and controls are in [security](security.md).

## Scope and ownership

v1.0.0 provides the shared foundation that a VORA project needs before it can deploy safely to AWS.

| Owner | Responsible for |
| --- | --- |
| This repository | State storage, the account's GitHub OIDC provider, platform pipeline roles, audit logging and alerts, shared modules and workflows |
| Each project | Its workloads, deployment and runtime roles, secrets, state contents, service alerts and costs |
| VORA Company Operating System and governance frameworks | Policy. This repository implements it. |

Shared storage does not mean shared access. A project role can reach only its own state prefix, secrets and resources.

v1.0.0 excludes VPCs, container platforms, Kubernetes, AI/ML infrastructure, AWS Organizations and multi-region resources. The [roadmap](roadmap.md) covers them.

### Reuse and project differences

VORA Platform Infrastructure must provide a reusable, configurable and extensible foundation, rather than impose identical infrastructure on every project.

Projects may adapt infrastructure components, supported dependency versions, resource configurations and deployment patterns according to their specific technical requirements.

Project-specific exceptions must be justified, reviewed and approved without silently weakening mandatory security and governance controls.

## Account and region

The foundation starts in one new AWS account in `ap-south-1`. Account ID, region and environment are inputs, so later accounts need configuration and not redesign. Until accounts are separated, one account contains every environment and limits isolation between them.

The platform can be used on the AWS Free Plan or a paid plan. The account needs the advanced AWS features, because accounts from the [new sign-up experience](https://docs.aws.amazon.com/accounts/latest/reference/supported-services-sign-up-new.html) support no multi-Region or cross-Region features. The Owner confirmed on 2026-12-27 that this account was created with the advanced sign-up. Before each deployment, the Owner confirms that the current plan provides the AWS services it needs. Free Plan accounts [close when the plan expires](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html) or when its credits run out. The Owner upgrades before either happens.

### Account controls managed by hand

The Owner reported on 2026-12-25 that these controls are set up in the AWS console. They are not verified here. Terraform does not import, change or duplicate them, so the pipeline cannot weaken the Owner's access or cost alerts.

| Control | Status |
| --- | --- |
| Owner access | Kept in the Owner's private record. Command-line work uses [temporary credentials](../infra/terraform/bootstrap/README.md#temporary-aws-access). |
| Cost | Monthly [budget](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html) with actual and forecast alerts, and [Cost Anomaly Detection](https://docs.aws.amazon.com/cost-management/latest/userguide/manage-ad.html). Alerts can arrive late and do not stop spending. |

- **IAM Identity Center** for account access needs AWS Organizations, which [ends the Free Plan](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html). It can follow with a paid plan.
- **Tags:** Terraform applies `project`, `environment`, `managed_by` and `scope`. The Owner must [activate them for billing](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/activating-tags.html) after the first deployment.

## Terraform structure

| Stack | Contents | Applied by |
| --- | --- | --- |
| `bootstrap` | State and plan storage, OIDC provider, pipeline roles and their permission boundaries, the role that forwards alerts, and secrets access | Repository owner, with temporary credentials |
| `audit` | CloudTrail trail, protected log bucket, alert rules and the alert topic | Release pipeline, after its own approval |
| `platform` | Release record at first, then shared services as they are approved | Release pipeline, after its own approval |

Keeping identity in `bootstrap` prevents the pipeline from increasing its own permissions. The Owner applies these changes by hand. Auditing has its own stack, role and approval, because the role that deploys `platform` must not control what watches it. No resource outside `audit` can be changed with the audit role. The release record is one parameter with the deployed version. It lets the complete pipeline run in AWS without risk to other resources. Each new service [adds its own permissions](../infra/terraform/bootstrap/README.md#adding-a-service-to-the-pipeline). A module is added when a second stack or project needs the same capability.

The state bucket is named `<prefix>-<account-id>-<region>-an` in the [account regional namespace](https://docs.aws.amazon.com/AmazonS3/latest/userguide/gpbucketnamespaces.html). State keys follow one pattern:

```text
<project>/<environment>/<stack>/terraform.tfstate
```

For example, `platform/shared/bootstrap/terraform.tfstate`. See [ADR 0002](decisions/0002-state-and-bootstrap.md).

The `bootstrap` stack checks in three places that the credentials belong to the approved account: the provider's allowed accounts, a precondition on the bucket and the backend's allowed accounts. The repository keeps this stack local-first because its bucket does not exist in a new account. The Owner enables the S3 backend only in an isolated checkout. The [bootstrap guide](../infra/terraform/bootstrap/README.md#backend-lifecycle) covers creation, the separately authorized move to S3, recovery and reconnecting.

## Delivery

```mermaid
flowchart LR
    PR["Pull request to dev<br/>offline checks"] --> Main["Reviewed release PR<br/>dev to main"]
    Main --> Release["Stable GitHub release"]
    Release --> Verify["Verify version,<br/>tag and commit"]
    Verify --> Audit["audit stack<br/>plan, approval, apply"]
    Audit --> Logs["Check log delivery<br/>and alert address"]
    Logs --> Plan["Plan platform<br/>plan role"]
    Plan --> Gate{"Owner approves<br/>exact plan"}
    Gate -->|Approved| Apply["Apply saved plan<br/>deploy role"]
    Gate -->|Rejected| Report
    Apply --> Check["Check release record<br/>and follow-up plan"]
    Check --> Report["Private message<br/>with the result"]
```

1. **Pull request.** Formatting, validation, mock tests, workflow linting, secret scanning and configuration scanning run without AWS access.
2. **Release.** Publishing a stable `vX.Y.Z` release starts the [release workflow](../.github/workflows/release.yml). Prereleases and commits outside `main` are rejected.
3. **Audit.** The pipeline plans the `audit` stack. If it changes, the Owner approves and the pipeline applies that plan. It then waits up to 20 minutes for working log delivery and a confirmed alert address.
4. **Platform plan.** The pipeline stores the saved plan privately, shows only its code, SHA-256 digest, storage key, object versions and resource counts, and sends the Owner a private message with the full plan, or only with its place if the message would be too long. The plan is left out if the alert topic has more than one subscription.
5. **Approval.** The Owner reads the plan in the message, or in the plan bucket for an `audit` plan or if no message arrived, checks that the waiting job shows the same plan code, and [approves or rejects](../infra/terraform/bootstrap/README.md#approve-a-plan) it.
6. **Apply.** The apply job downloads that exact object version, checks the digest and applies it. Only [one release](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency) runs at a time.
7. **Verification and result.** A follow-up plan must show no changes and the release record must match. The run shows the result, and the pipeline sends it to the Owner, also after a failure or rejection. Only GitHub shows a release that failed step 2.

A failed deployment stops and sends a message. Recovery uses a new plan, a reviewed patch release, or an [owner-run procedure](../infra/terraform/bootstrap/README.md#recover-an-interrupted-release) for an abandoned lock or a resource that was created halfway. The pipeline never destroys resources automatically, although an approved plan can contain a deletion. The audit role cannot delete the trail, the log bucket, the topic or an alert rule, so the Owner makes that kind of change by hand. It [can remove some settings](../infra/terraform/bootstrap/README.md#controls) of the log bucket. See [ADR 0003](decisions/0003-release-delivery.md).

### Synchronizing main into dev

A release adds a merge commit to `main`, and a hotfix adds its own commit. Neither is in `dev` until `main` is merged back.

1. After every release or hotfix, the Owner opens a pull request from `main` to `dev`.
2. `Quality gate` must pass on the result of merging it with the current `dev`. If `dev` moves, close and reopen the pull request to start a new run.
3. The Owner merges it with a **merge commit**. A squash merge or cherry-pick copies the changes but not the history, so `dev` would still be behind `main`.
4. Run `git fetch origin`, then `git log --oneline origin/dev..origin/main`. The second command must show nothing. Without the fetch, the result can come from outdated local references.

Complete this before the next release pull request, because `main` accepts only an up-to-date branch. The `dev` ruleset does not require one, for the [reason in the adoption record](adoption.md#required-status-checks). Do not use GitHub's option to update the branch on a sync pull request, because its source branch is `main`.

The Owner used this procedure for the first time after [`v0.1.0`](evidence/issue-13.md#first-release-evidence).

### Continuous integration

**Status:** implemented. All checks passed locally and on GitHub for the first pull request. See the [evidence](evidence/issue-7.md#issue-7-integrated-implementation). A failed or skipped check blocks merging to `dev`, as shown by the [enforcement results](adoption.md#enforcement-results). Blocking on `main` is not yet verified.

The [workflow](../.github/workflows/ci.yml) runs on pushes to feature branches and on pull requests to `dev` and `main`. A newer run for the same branch or pull request cancels the older one.

| Check | What it does |
| --- | --- |
| Terraform format | Checks formatting with the reference version |
| Terraform 1.11.0 and Terraform 1.17.3 | Run the [CI regression tests](../tests/ci/test_ci.py). Then run `init` without a backend, `validate` and the mock tests in every stack, and confirm that every planned test passed and no lock file changed. |
| Runbook tests | Run the bootstrap guide's commands with synthetic state |
| Workflow lint | Runs actionlint and ShellCheck, and requires full commit SHA pins |
| Secret scan | Runs Gitleaks on the current files and on the commits that the change adds |
| Terraform security scan | Runs Trivy with the checks built into its pinned release |
| Quality gate | Fails unless every check above succeeded. A failed, cancelled or skipped check fails it. |

`Quality gate` is the only check to require, so adding a check needs no settings change. Branch pushes report `Quality gate (push)` instead, because they test the branch alone and not the merge result.

**Security boundary**

- The token can only read repository contents, and checkout does not store it.
- Jobs receive no project secrets, AWS credentials or OIDC token, and use no caches or artifacts.
- Actions are pinned to commit SHAs. Tools are pinned to a version and a SHA-256 digest, so a replaced file stops the job.
- Findings show the rule and location of a possible secret, not its value.
- The workflow does not use path filters, which could leave a check unreported.

**Limits**

- A pull request can change the workflow and the scripts that check it. Check workflow and `tests/ci/` changes closely in the [required reviews](adoption.md#review-policy).
- The secret scan does not cover older history. That review belongs to the [publication gate](security.md#publication-gate).
- Runner images and their preinstalled tools, such as `git` and `jq`, are maintained by GitHub and can change.

**Adding code**

- A new stack or reusable module needs no workflow change. CI finds every directory with tracked Terraform files and requires a committed lock file and tests in each. The [test rules](../infra/terraform/README.md#test-rules) explain this.
- A new job must also be added to `needs` and `REQUIRED` in the quality gate. The regression tests fail if it is missing.

### Versions and releases

Approved by the Owner on 2026-12-23.

- **This repository:** CI tests Terraform 1.11.0, the lowest supported version, and 1.17.3, the current reference version. These versions and their checksums make its own tests repeatable. Other versions within the constraint are allowed but not tested.
- **Projects that use the platform:** each project chooses its Terraform version, provider versions, lock file, configuration, environment settings and CI/CD. A project that uses a platform module must also meet that module's version constraints, because Terraform applies the [constraints of every module](https://developer.hashicorp.com/terraform/language/expressions/version-constraints) together.
- **Releases:** the platform has its own release cycle. A new Terraform or provider release does not require a platform release. Platform releases follow changes to the platform, compatibility needs, security fixes and the [versioning policy](roadmap.md#versioning).

**Future enhancement, not implemented:** reusable GitHub Actions workflows, started with `workflow_call`, that take settings such as the Terraform version as inputs. [ADR 0005](decisions/0005-reuse-and-versioning.md) covers reuse in general.

### Early releases

Versions `v0.y.z` can exercise the pipeline before v1.0.0, as [Semantic Versioning](https://semver.org/) allows for initial development. The first one, `v0.1.0`, was [deployed](evidence/issue-13.md#first-release-evidence) on 2026-12-27.

## Operations

| Capability | v1.0.0 design |
| --- | --- |
| Audit | CloudTrail management events of every Region in a protected bucket with [log file validation](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/best-practices-security.html), kept for one year |
| Monitoring | [Email alerts](security.md#monitoring-and-incidents) for root activity, use of the audit and deploy roles, and changes to identities, auditing, alerts and the state, plan and log buckets |
| Drift detection | Daily [read-only check](../.github/workflows/drift.yml) against the deployed release. It reports drift and never corrects it. See [ADR 0006](decisions/0006-scheduled-drift-detection.md). |
| Error reporting | Private message with the release and the result of each stage. The private log has the details, and public output contains status only. |
| Cost | [Budget and anomaly alerts managed by hand](#account-controls-managed-by-hand), required cost tags and a monthly review |
| Deployment record | The deployed version in AWS. The workflow run keeps the commit, plan digest, approver, result and time. |
| Recovery | State bucket versioning, a tested state restore, and bootstrap rebuild from code |

**Recovery target:** restore the state within one working day and lose at most the latest change. The Owner set it on 2026-12-27. A restore of an [isolated test state](evidence/issue-13.md#aws-bootstrap-evidence) took 149 seconds. A restore of a real state has not been needed. Alert contacts and budget values stay in the Owner's private record.

## Retired AWS configuration

The previous AWS account is inactive. Its state and resources are not migrated or reused. Git history is preserved, subject to the [publication gate](security.md#publication-gate).

| Item | Status |
| --- | --- |
| Terraform documentation | Account-specific values removed as part of Issue #2 |
| `locals.tf`, `bootstrap.tftest.hcl` and `backend.tfbackend.example` in `infra/terraform/bootstrap` | Issue #4. Fixed account and bucket values replaced with validated inputs, placeholders and synthetic test values. |
| `backend.tf` | Issue #4. The active S3 backend was removed to support a fresh bootstrap. `backend.tf.example` holds the block for the Owner's isolated checkout. |
| Ignored local state, plans and provider cache | Deleted by the Owner, 2026-12-27 |

Phase 1 is complete when a search for the retired account ID finds nothing in the working tree, and formatting, validation and mock tests pass.

## Implementation phases

[Issue #13](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/issues/13) covers all remaining phases. Each phase needs its own approval and verification. The [first release](evidence/issue-13.md#first-release-evidence) gave the evidence for phase 5 and the detected drift for phase 6. The Owner accepted phase 6 [without a test of the budget notification](evidence/issue-13.md#limits-of-the-first-release-evidence) on 2026-12-27. Phase 7 remains.

| Phase | Outcome | Evidence required |
| --- | --- | --- |
| Foundation (Issue #2) | Governance and architecture accepted | Independent review, which was not recorded, and Owner acceptance |
| Governance alignment (Issue #13) | Current framework versions applied. Completed before AWS bootstrap. | [Activation record](adoption.md#activation-record) with no open checks |
| 1. Clean configuration | No retired AWS values; stack accepts any approved account | Empty search result; offline tests pass |
| 2. Continuous integration | Required checks and branch and tag protection | A failing check and a direct push are both blocked |
| 3. Publication | Repository is public after the publication gate | Scan results, review record and control readback |
| 4. AWS bootstrap | State storage in the new account, then protected GitHub environments, OIDC and roles | Reviewed plan, state restore test and denied-access tests |
| 5. Release pipeline | Approved releases deploy `audit`, then `platform` | Audit log delivery check, synthetic alert, and rejected, failed and successful runs with a matching plan digest |
| 6. Operations | Drift and cost controls | Detected test drift and budget notification |
| 7. v1.0.0 | Stable release | Review by a different AI tool, Owner approval of the exact release candidate, and closed acceptance criteria |

The `audit` stack comes before `platform` in every release, so that changes to `platform` are recorded and [alerts based on CloudTrail events](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-service-event-cloudtrail.html) can work. The creation of the roles and of the trail itself happens before any trail exists. CloudTrail [event history](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html) keeps those events for 90 days.

Publication comes before AWS deployment because GitHub enforces [required environment reviewers](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) only on public repositories under the Free, Pro and Team plans.

## Design for expansion

The [roadmap](roadmap.md#what-v100-must-allow-for) lists the v1.0.0 choices that let later releases add accounts, networks and compute without moving existing state.
