# Architecture

**Status: target design.** The state storage in the `bootstrap` stack and the [CI workflow](#continuous-integration) are implemented as code and tested offline. Nothing described here is deployed. Decisions and their approval status are in [decisions](decisions/README.md), and controls are in [security](security.md).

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

The platform can be used on the AWS Free Plan or a paid plan. Before each deployment, the Owner confirms that the current plan provides the AWS services it needs. Free Plan accounts [close when the plan expires](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html) or when its credits run out. The Owner upgrades before either happens.

### Account controls managed by hand

The Owner reported on 2026-12-25 that these controls are set up in the AWS console. They are not verified here. Terraform does not import, change or duplicate them, so the pipeline cannot weaken the Owner's access or cost alerts, and the alert address stays out of state.

| Control | Status |
| --- | --- |
| Root user | MFA on, no access keys |
| Administrator | One IAM user with MFA and no access keys, with rights from a group. Command-line work uses [temporary credentials](../infra/terraform/bootstrap/README.md#temporary-administrator-access). |
| Cost | Monthly [budget](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html) with actual and forecast alerts, and [Cost Anomaly Detection](https://docs.aws.amazon.com/cost-management/latest/userguide/manage-ad.html). Alerts can arrive late and do not stop spending. |

- **IAM Identity Center** for account access needs AWS Organizations, which [ends the Free Plan](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html). It can follow with a paid plan.
- **Tags:** Terraform applies `project`, `environment`, `managed_by` and `scope`. The Owner must [activate them for billing](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/activating-tags.html) after the first deployment.

## Terraform structure

| Stack | Contents | Applied by |
| --- | --- | --- |
| `bootstrap` | State and plan storage, OIDC provider, pipeline roles and their permission boundary, secrets access, and audit logging and alerts (both planned) | Repository owner, with temporary credentials |
| `platform` | Release record at first, then shared services as they are approved | Approved release pipeline, automatically after approval |

Keeping identity, audit logging and alerts in `bootstrap` prevents the pipeline from increasing its own permissions or weakening the controls that watch it. The Owner applies these changes by hand. The release record is one parameter with the deployed version. It lets the complete pipeline run in AWS without risk to other resources. Each new service [adds its own permissions](../infra/terraform/bootstrap/README.md#adding-a-service-to-the-pipeline). A module is added when a second stack or project needs the same capability.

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
    Verify --> Plan["Create plan<br/>read-only role"]
    Plan --> Gate{"Human approval<br/>of exact plan"}
    Gate -->|Approved| Apply["Apply saved plan<br/>deploy role"]
    Gate -->|Rejected| Stop["Stop, no change"]
    Apply --> Check["Health checks and<br/>follow-up plan"]
    Check -->|Pass| Done["Record deployment"]
    Check -->|Fail| Incident["Alert and<br/>open incident"]
```

1. **Pull request.** Formatting, validation, mock tests, workflow linting, secret scanning and configuration scanning run without AWS access.
2. **Candidate plan.** Before a release, an authorized person can start a plan for the reviewed commit. It uses the read-only role and changes nothing.
3. **Release.** Publishing a stable `vX.Y.Z` release starts deployment. Prereleases and commits outside `main` are rejected.
4. **Plan and approval.** The pipeline stores the saved plan privately and shows only its SHA-256 digest and resource counts. The approver reviews the full plan using temporary AWS access.
5. **Apply.** The deploy role checks the digest and applies that exact plan. Only [one deployment](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency) runs at a time.
6. **Verification.** Health checks and a follow-up plan must pass before the deployment is recorded as successful.

A failed deployment stops and raises an alert. Recovery uses a reviewed patch release, or an owner-run procedure for urgent cases. The pipeline never destroys resources automatically. See [ADR 0003](decisions/0003-release-delivery.md).

### Synchronizing main into dev

A release adds a merge commit to `main`, and a hotfix adds its own commit. Neither is in `dev` until `main` is merged back.

1. After every release or hotfix, the Owner opens a pull request from `main` to `dev`.
2. `Quality gate` must pass on the result of merging it with the current `dev`. If `dev` moves, close and reopen the pull request to start a new run.
3. The Owner merges it with a **merge commit**. A squash merge or cherry-pick copies the changes but not the history, so `dev` would still be behind `main`.
4. Run `git fetch origin`, then `git log --oneline origin/dev..origin/main`. The second command must show nothing. Without the fetch, the result can come from outdated local references.

Complete this before the next release pull request, because `main` accepts only an up-to-date branch. The `dev` ruleset does not require one, for the [reason in the adoption record](adoption.md#required-status-checks). Do not use GitHub's option to update the branch on a sync pull request, because its source branch is `main`.

No release has taken place yet, so this procedure has not been used.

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

Versions `v0.y.z` can exercise the pipeline before v1.0.0, as [Semantic Versioning](https://semver.org/) allows for initial development.

## Operations

| Capability | v1.0.0 design |
| --- | --- |
| Audit | CloudTrail management events in a protected bucket with [log file validation](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/best-practices-security.html) |
| Monitoring | Alerts for pipeline failure, privileged role use, root sign-in and changes to audit or state controls |
| Drift detection | Scheduled [read-only check](https://developer.hashicorp.com/terraform/cli/commands/plan). It reports drift and never corrects it. See [ADR 0006](decisions/0006-scheduled-drift-detection.md). |
| Error reporting | Private notification with severity, release, stage and next action. Public output contains status only. |
| Cost | [Budget and anomaly alerts managed by hand](#account-controls-managed-by-hand), required cost tags and a monthly review |
| Deployment record | Release, commit, plan digest, approver, result and verification time |
| Recovery | State bucket versioning, a tested state restore, and bootstrap rebuild from code |

**Recovery target:** restore the state within one working day and lose at most the latest change. The Owner set it on 2026-12-27. It has not been tested. Alert contacts and budget values stay in the Owner's private record.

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

[Issue #13](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/issues/13) covers all remaining phases. Each phase needs its own approval and verification.

| Phase | Outcome | Evidence required |
| --- | --- | --- |
| Foundation (Issue #2) | Governance and architecture accepted | Independent review, which was not recorded, and Owner acceptance |
| Governance alignment (Issue #13) | Current framework versions applied. Completed before AWS bootstrap. | [Activation record](adoption.md#activation-record) with no open checks |
| 1. Clean configuration | No retired AWS values; stack accepts any approved account | Empty search result; offline tests pass |
| 2. Continuous integration | Required checks and branch and tag protection | A failing check and a direct push are both blocked |
| 3. Publication | Repository is public after the publication gate | Scan results, review record and control readback |
| 4. AWS bootstrap | State, audit trail and alerts in the new account, then OIDC and roles | Reviewed plan, state restore test, audit log delivery check, synthetic alert and denied-access tests |
| 5. Release pipeline | Approved releases deploy automatically | Rejected, failed and successful runs with a matching plan digest |
| 6. Operations | Drift and cost controls | Detected test drift and budget notification |
| 7. v1.0.0 | Stable release | Review by a different AI tool, Owner approval of the exact release candidate, and closed acceptance criteria |

The audit trail comes before the release pipeline, so that the first deployment is recorded and [alerts based on CloudTrail events](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-service-event-cloudtrail.html) can work.

Publication comes before AWS deployment because GitHub enforces [required environment reviewers](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) only on public repositories under the Free, Pro and Team plans.

## Design for expansion

The [roadmap](roadmap.md#what-v100-must-allow-for) lists the v1.0.0 choices that let later releases add accounts, networks and compute without moving existing state.
