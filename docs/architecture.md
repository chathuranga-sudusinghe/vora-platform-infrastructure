# Architecture

**Status: target design.** The state storage in the `bootstrap` stack is implemented as code and tested offline. Nothing described here is deployed. Decisions and their approval status are in [decisions](decisions/README.md), and controls are in [security](security.md).

## Scope and ownership

v1.0.0 provides the shared foundation that a VORA project needs before it can deploy safely to AWS.

| Owner | Responsible for |
| --- | --- |
| This repository | State storage, the account's GitHub OIDC provider, platform pipeline roles, audit logging, budgets and alerts, shared modules and workflows |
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

The Free Plan is for exploration only. Free Plan accounts [close when the plan expires](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html), so a paid-plan decision is required before any project relies on the platform.

## Terraform structure

| Stack | Contents | Applied by |
| --- | --- | --- |
| `bootstrap` | State and plan storage, OIDC provider, pipeline roles and their permission boundaries | Repository owner, with temporary credentials |
| `platform` | Audit logging, budgets, alerts and other shared services | Approved release pipeline |

Keeping identity in `bootstrap` prevents the pipeline from increasing its own permissions. A module is added when a second stack or project needs the same capability.

The state bucket is named `<prefix>-<account-id>-<region>-an` in the account regional namespace. State keys follow one pattern:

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
5. **Apply.** The deploy role checks the digest and applies that exact plan. Only one deployment runs at a time.
6. **Verification.** Health checks and a follow-up plan must pass before the deployment is recorded as successful.

A failed deployment stops and raises an alert. Recovery uses a reviewed patch release, or an owner-run procedure for urgent cases. The pipeline never destroys resources automatically. See [ADR 0003](decisions/0003-release-delivery.md).

Versions `v0.y.z` can exercise the pipeline before v1.0.0, as Semantic Versioning allows for initial development.

## Operations

| Capability | v1.0.0 design |
| --- | --- |
| Audit | CloudTrail management events in a protected bucket with log file validation |
| Monitoring | Alerts for pipeline failure, privileged role use, root sign-in and changes to audit or state controls |
| Drift detection | Scheduled read-only check. It reports drift and never corrects it. See [ADR 0006](decisions/0006-scheduled-drift-detection.md). |
| Error reporting | Private notification with severity, release, stage and next action. Public output contains status only. |
| Cost | Monthly budget, forecast and actual alerts, required cost tags and a monthly review |
| Deployment record | Release, commit, plan digest, approver, result and verification time |
| Recovery | State bucket versioning, a tested state restore, and bootstrap rebuild from code |

Alert contacts, budget values and recovery targets are set before AWS bootstrap.

## Retired AWS configuration

The previous AWS account is inactive. Its state and resources are not migrated or reused. Git history is preserved, subject to the [publication gate](security.md#publication-gate).

| Item | Status |
| --- | --- |
| Terraform documentation | Account-specific values removed as part of Issue #2 |
| `locals.tf`, `bootstrap.tftest.hcl` and `backend.tfbackend.example` in `infra/terraform/bootstrap` | Issue #4. Fixed account and bucket values replaced with validated inputs, placeholders and synthetic test values. |
| `backend.tf` | Issue #4. The active S3 backend was removed to support a fresh bootstrap. `backend.tf.example` holds the block for the Owner's isolated checkout. |
| Ignored local state, plans and provider cache | Pending. The repository owner archives or deletes them. They are never used with the new account. |

Phase 1 is complete when a search for the retired account ID finds nothing in the working tree, and formatting, validation and mock tests pass.

## Implementation phases

Each phase needs its own issue, approval and verification.

| Phase | Outcome | Evidence required |
| --- | --- | --- |
| Foundation (Issue #2) | Governance and architecture accepted | Independent review and owner acceptance |
| 1. Clean configuration | No retired AWS values; stack accepts any approved account | Empty search result; offline tests pass |
| 2. Continuous integration | Required checks and branch and tag protection | A failing check and a direct push are both blocked |
| 3. Publication | Repository is public after the publication gate | Scan results, review record and control readback |
| 4. AWS bootstrap | State, OIDC and roles in the new account | Reviewed plan, denied-access tests and state restore test |
| 5. Release pipeline | Approved releases deploy automatically | Rejected, failed and successful runs with a matching plan digest |
| 6. Operations | Audit, alerts, drift and cost controls | Synthetic alert, detected test drift and budget notification |
| 7. v1.0.0 | Stable release | Independent review of the release candidate and closed acceptance criteria |

Publication comes before AWS deployment because GitHub enforces required environment reviewers only on public repositories under the Free, Pro and Team plans.

## Design for expansion

The [roadmap](roadmap.md#what-v100-must-allow-for) lists the v1.0.0 choices that let later releases add accounts, networks and compute without moving existing state.
