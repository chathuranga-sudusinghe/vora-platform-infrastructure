# Security

**Status: deployed.** State storage, the GitHub environments, the pipeline roles, the audit trail and the alerts exist since 2026-12-27. The [adoption record](adoption.md) and the [evidence](evidence/issue-13.md#first-release-evidence) show what is tested and what was checked in AWS. Alignment with a standard is not certification.

Report vulnerabilities through the [private reporting policy](https://github.com/chathuranga-sudusinghe/.github/blob/main/SECURITY.md).

## Principles

- Deny by default and grant each identity only what its task needs.
- Use [temporary credentials](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html). Store no long-lived AWS keys.
- Separate proposing, approving and applying a change.
- Assume workflow logs, summaries and artifacts are public.
- Fail closed when a check, approval or identity cannot be verified.

## Main threats

| Threat | Controls |
| --- | --- |
| Untrusted pull request reaches AWS | No AWS access in pull request workflows, read-only workflow tokens, no [privileged trigger](https://docs.github.com/en/actions/reference/security/secure-use) with pull request code |
| Another repository, branch or workflow assumes a role | AWS accepts only the exact OIDC audience, repository with its immutable IDs, and environment. GitHub limits which branches and tags can use each environment. The release workflow checks that the tag belongs to `main`. AWS does not check which workflow asks. |
| Compromised action or dependency | Actions [pinned to full commit SHAs](https://docs.github.com/en/actions/reference/security/secure-use), locked providers, reviewed updates |
| Pipeline increases its own permissions or hides its actions | Identity managed in the owner-applied bootstrap stack. Auditing and alerts in their own stack, with a separate role and approval. [Permission boundaries](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html) |
| Applied change differs from the approved plan | Private saved plan, bound by S3 object version and SHA-256 digest. Single deployment at a time. |
| Audit role is misused | Own environment and approval, an alert when it is used (not for the first deployment, which creates the alerts), and no permission to stop the trail or delete logs, the topic or alert rules. [What remains](#limits-of-the-audit-role) |
| State or plan is disclosed | Private encrypted storage, per-project access, no plan or state in logs or artifacts |
| State is lost or damaged | Versioning, native locking, deletion protection, tested restore |
| Secret enters code, state or logs | Secrets Manager, write-only values, secret scanning |
| Approval gate is bypassed | [Required reviewer](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments), administrator bypass disabled, privileged role alerts |
| Unexpected cost | Budgets, forecast alerts, cost tags |

## Identity and access

| Identity | Access | Used by |
| --- | --- | --- |
| Owner access | Temporary credentials, protected with multi-factor authentication | Bootstrap, recovery and plan review |
| Plan role | Read the state and settings of `audit` and `platform`, hold the state lock, store plans and private logs, and send pipeline messages. It sees the names of audit log files, not their contents. | Plan, check, report and drift jobs |
| Audit role | Change only `audit` resources, within its own permission boundary. It cannot read log files. | Approved audit job |
| Deploy role | Change only `platform` resources, within its own permission boundary. It has no access to audit logs, the trail, alerts or bucket settings. | Approved platform job |
| Alert forwarder role | Send events to the event bus of the home Region | Alert rules in other Regions |
| Project roles | Own state prefix, secrets and resources | Each project |

GitHub includes [immutable owner and repository IDs](https://docs.github.com/en/actions/reference/security/oidc) in the OIDC subject for repositories created after 15 July 2026. Trust policies match the complete subject and the [`sts.amazonaws.com` audience](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws#adding-the-identity-provider-to-aws), for example:

```text
repo:<owner>@<owner-id>/<repository>@<repository-id>:environment:<environment>
```

The boundaries use explicit denials for storage and other services, because a [resource policy](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html) can grant access to a role session despite an implicit denial.

AWS compares the complete subject, so a wrong value stops the sign-in and gives no access. All three pipeline roles [accepted real tokens](evidence/issue-13.md#first-release-evidence) in the first release.

### Possible later identities

None of these exists. The list is guidance since 2026-12-27. Creating one needs a reviewed change with its own approval, and each uses temporary credentials.

| Identity | Access | Add it when |
| --- | --- | --- |
| Read-only role | View settings, without state, plans, log files or secrets | Someone must inspect the account without being able to change it |
| Billing role | View costs and manage budgets | Another person reviews costs |
| Security auditor role | Read the audit logs and security settings, without changing them | A reviewer who does not deploy must inspect the logs |
| Project role | Deploy one project, with access only to its own state prefix, secrets and resources | A project deploys to this account. It is created with that project. |

Every person gets their own identity. Identities and credentials are never shared.

### Limits of the audit role

The audit role must be able to change audit settings, so it could weaken them: redirect the trail, turn off an alert rule, shorten retention, change the log bucket or topic policy, or add a dead-letter queue, which [`events:TargetArn`](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-use-conditions.html) does not cover. It could also subscribe another address to the alerts. Before it sends a plan, the pipeline [counts the subscriptions](https://docs.aws.amazon.com/sns/latest/api/API_GetTopicAttributes.html) and leaves the plan text out if there is more than one. The audit check and the drift check fail in that case. The count can be late, so a second address could still receive a plan or an alert. This is an [accepted risk](decisions/0002-state-and-bootstrap.md#consequences). Read every audit plan in the plan bucket before approving it. After the first deployment, which creates the alerts, an alert reports each use of the role, but a change to alerting could stop later alerts.

## Secrets

- [Secrets Manager](https://docs.aws.amazon.com/secretsmanager/latest/userguide/best-practices.html) holds secret values under `<project>/<environment>/<name>`. Each project role can read only its own path, set by [tags on the role](../infra/terraform/bootstrap/README.md#project-secrets).
- Terraform may manage the secret container, policy and rotation settings. Values are set outside Terraform or through [write-only arguments](https://developer.hashicorp.com/terraform/language/manage-sensitive-data), so they stay out of state and plans.
- The repository and its logs show the role names, the resource names without the account ID, and for each plan its code, digest, key, object versions and resource counts. None of these gives access.
- The account ID and alert address are environment secrets in GitHub, which [masks them in logs](https://docs.github.com/en/actions/reference/security/secure-use). The [sign-in action](https://github.com/aws-actions/configure-aws-credentials/blob/789683517d297d8e6dae7a179e3ab5483a61a739/src/helpers.ts) also sets the account ID and the role session ARN as masked step outputs. The workflows do not pass them on. Masking can miss a changed form of a value, so the scripts do not print them either.
- The approval message contains the full plan if it fits, including the account ID and resource names. Terraform hides values that are marked as sensitive. The plan is then also in the Owner's mailbox, which needs its own strong protection.
- The alert address is also stored in the private state and plan of the `audit` stack.
- On suspected exposure, revoke or rotate first, then investigate.

## Repository and workflow controls

- `dev` and `main` require a pull request, resolved conversations and passing checks. Force pushes and deletion are blocked.
- Release tags cannot be moved or deleted, and only the Owner can create them. This matters because a release runs the workflow file of its own tag. Releases must use GitHub's [immutable releases](https://docs.github.com/en/code-security/concepts/supply-chain-security/immutable-releases). The setting is enabled since 2026-12-27.
- Workflow tokens are read-only by default. Only jobs that assume a role receive `id-token: write`.
- Environments accept only approved tags or branches. Applying a plan requires a reviewer and administrators cannot bypass the rule. The Owner [created and protected them](../infra/terraform/bootstrap/README.md#github-access) before the AWS roles, because a workflow that names a missing environment [creates it without protection](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments).
- Before merge, a different AI tool that took no part in the implementation reviews every pull request, checks pass and the Owner approves. See the [review policy](adoption.md#review-policy).

## Monitoring and incidents

Alerts and pipeline messages go to one private email address, which the Owner confirms once.

| Message | Sent by |
| --- | --- |
| Management events of the root user, including read-only ones, in the [Regions with rules](#monitoring-limits) | [EventBridge rules](../infra/terraform/audit/alerts.tf) |
| Attempts to sign in to the audit or deploy role, in the same Regions | The same rules |
| Changes in IAM, CloudTrail, EventBridge or SNS, and to the settings of the state, plan and log buckets, in the same Regions | The same rules |
| A plan that waits for approval, with its full text and code, and the result of a release | [Release workflow](../.github/workflows/release.yml) |
| Drift, a trail without delivery in two days, or a failed check | [Drift workflow](../.github/workflows/drift.yml) |

<a id="monitoring-limits"></a>Limits:

- Messages can be late or fail to arrive, and the pipeline does not wait for them. The page of the run always shows a waiting approval and the result.
- Whoever can publish to the alert topic could send a false message with a real plan code, because the code is public. The [approval steps](../infra/terraform/bootstrap/README.md#approve-a-plan) say when to read the stored plan instead.
- The release does not notice a trail that stops while a `platform` plan waits for approval. A change to the trail causes an alert, but a delivery failure does not. The daily drift check finds both, but only after the first `platform` deployment.
- One action can cause two alerts, for example when the root user changes IAM.
- The alert topic is created by the first audit deployment. Before that, only GitHub shows that an approval is waiting or that a run failed.
- The rules report events that are recorded in the home Region, `us-east-1`, `us-east-2` or `us-west-2`. The trail records every Region.
- Reading, writing or deleting objects in the buckets raises no alert, because the trail records management events only.
- An alert can contain text that an attacker chose, such as a user name. It never contains a link.

### Response


1. **Contain.** Stop deployments, disable the affected role or trust, and rotate exposed secrets.
2. **Preserve.** Keep audit logs, the release, commit and plan digest. Store sensitive evidence privately.
3. **Recover.** Restore from a reviewed release or verified state version, then run a follow-up plan.
4. **Learn.** Record cause, impact and corrective action. Verify the affected control before resuming.

| Severity | Example | Response |
| --- | --- | --- |
| Critical | Exposed credential, unauthorized access, lost audit logs | Contain immediately and stop all deployments |
| High | Failed production deployment, unexplained drift in identity or state controls | Stop related deployments and investigate the same day |
| Normal | Budget warning, low-risk drift | Review in planned work |

## Publication gate

The repository has been public since 2026-12-24. The [adoption record](adoption.md#publication-readiness) holds the evidence and status of each item. If the repository is made private again, complete this gate before the next change to public. The full procedure is the [central public-release gate](https://github.com/chathuranga-sudusinghe/.github/blob/c9fa06ffd671a35823a057291087fb37ebedd527/docs/repository-setup-checklist.md#in-place-public-release-readiness).

- [ ] **Scope:** branches, tags, commits, pull requests, issues, releases and workflow records are listed.
- [ ] **Secrets:** an approved scanner has checked the full Git history and findings are resolved.
- [ ] **Confidentiality:** retired account references, private company material, names and contact details are reviewed. History is not rewritten.
- [ ] **Rights and license:** ownership is confirmed and the license is approved and added.
- [ ] **Controls:** branch and tag rules, workflow permissions and reporting routes are verified, with checks planned for immediately after the change.
- [ ] **Review:** the exact disclosure scope has the review that the [review policy](adoption.md#review-policy) and any external obligation require, and the Owner has approved it.
- [ ] **Decision:** the repository owner approves and performs the visibility change, including the GitHub Archive Program choice.

After publication, confirm secret scanning, push protection, dependency alerts, rulesets and environment approval before any AWS role is trusted.

## Standards mapping

| NIST CSF 2.0 function | Where it is addressed |
| --- | --- |
| Govern | [Adoption record](adoption.md), [decisions](decisions/README.md) |
| Identify | [Ownership](architecture.md#scope-and-ownership), [threats](#main-threats) |
| Protect | [Identity](#identity-and-access), [secrets](#secrets), [workflow controls](#repository-and-workflow-controls) |
| Detect | [Operations](architecture.md#operations) |
| Respond and recover | [Incidents](#monitoring-and-incidents), state restore |

NIST SSDF guides secure development. The CIS AWS Foundations Benchmark is assessed during AWS bootstrap, and AWS Well-Architected during release review. ISO/IEC 27001 gives management context only. Editions and limits are in the [reference register](references.md).
