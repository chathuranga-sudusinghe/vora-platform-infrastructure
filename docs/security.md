# Security

**Status: target design.** Controls below are planned unless the [adoption record](adoption.md) shows evidence. Alignment with a standard is not certification.

Report vulnerabilities through the [private reporting policy](https://github.com/chathuranga-sudusinghe/.github/blob/main/SECURITY.md).

## Principles

- Deny by default and grant each identity only what its task needs.
- Use [temporary credentials](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html). Store no long-lived AWS keys.
- Separate proposing, approving and applying a change.
- Assume workflow logs, summaries and artifacts are public.
- Fail closed when a check, approval or identity cannot be verified.

## Main threats

| Threat | Planned controls |
| --- | --- |
| Untrusted pull request reaches AWS | No AWS access in pull request workflows, read-only workflow tokens, no [privileged trigger](https://docs.github.com/en/actions/reference/security/secure-use) with pull request code |
| Another repository, branch or workflow assumes a role | Exact OIDC audience and subject, immutable repository IDs, environment tag rules |
| Compromised action or dependency | Actions [pinned to full commit SHAs](https://docs.github.com/en/actions/reference/security/secure-use), locked providers, reviewed updates |
| Pipeline increases its own permissions or hides its actions | Identity, audit logging and alerts managed in the owner-applied bootstrap stack, [permission boundaries](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html) |
| Applied change differs from the approved plan | Private saved plan, digest check, single deployment at a time |
| State or plan is disclosed | Private encrypted storage, per-project access, no plan or state in logs or artifacts |
| State is lost or damaged | Versioning, native locking, deletion protection, tested restore |
| Secret enters code, state or logs | Secrets Manager, write-only values, secret scanning |
| Approval gate is bypassed | [Required reviewer](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments), administrator bypass disabled, privileged role alerts |
| Unexpected cost | Budgets, forecast alerts, cost tags |

## Identity and access

| Identity | Access | Used by |
| --- | --- | --- |
| Owner administration | Temporary, with multi-factor authentication | Bootstrap, recovery and plan review |
| Plan role | Read platform configuration and state, manage its lock, and write new plan objects | Plan and drift workflows |
| Deploy role | Change only `platform` resources, within a permission boundary. It has no access to audit logs, the trail, alerts or bucket settings. | Approved deployment job |
| Project roles | Own state prefix, secrets and resources | Each project |

GitHub includes [immutable owner and repository IDs](https://docs.github.com/en/actions/reference/security/oidc) in the OIDC subject for repositories created after 15 July 2026. Trust policies match the complete subject and the [`sts.amazonaws.com` audience](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws#adding-the-identity-provider-to-aws), for example:

```text
repo:<owner>@<owner-id>/<repository>@<repository-id>:environment:<environment>
```

The boundary uses explicit denials for storage and other services, because a [resource policy](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html) can grant access to a role session despite an implicit denial.

Confirm the subject from a real token before creating the trust policy. The root user is protected with multi-factor authentication, has no access keys and is not used for routine work.

## Secrets

- [Secrets Manager](https://docs.aws.amazon.com/secretsmanager/latest/userguide/best-practices.html) holds secret values under `<project>/<environment>/<name>`. Each project role can read only its own path, set by [tags on the role](../infra/terraform/bootstrap/README.md#project-secrets).
- Terraform may manage the secret container, policy and rotation settings. Values are set outside Terraform or through [write-only arguments](https://developer.hashicorp.com/terraform/language/manage-sensitive-data), so they stay out of state and plans.
- Account IDs and role names are not secrets, but documentation uses placeholders to avoid tying it to one account.
- On suspected exposure, revoke or rotate first, then investigate.

## Repository and workflow controls

- `dev` and `main` require a pull request, resolved conversations and passing checks. Force pushes and deletion are blocked.
- Release tags cannot be moved or deleted. Releases must use GitHub's [immutable releases](https://docs.github.com/en/code-security/concepts/supply-chain-security/immutable-releases). Confirm that the setting is enabled before the first release.
- Workflow tokens are read-only by default. Only jobs that assume a role receive `id-token: write`.
- Environments accept only approved tags or branches. Deployment requires a reviewer and administrators cannot bypass the rule.
- Before merge, a different AI tool that took no part in the implementation reviews every pull request, checks pass and the Owner approves. See the [review policy](adoption.md#review-policy).

## Monitoring and incidents

Alerts cover pipeline failures, root sign-in, privileged role use, and changes to audit, state or identity controls. They go to a private channel.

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

The repository has been public since 2026-12-24, by decision of the Owner. The [adoption record](adoption.md#publication-readiness) holds the evidence and status of each item. If the repository is made private again, complete this gate before the next change to public. The full procedure is the [central public-release gate](https://github.com/chathuranga-sudusinghe/.github/blob/c9fa06ffd671a35823a057291087fb37ebedd527/docs/repository-setup-checklist.md#in-place-public-release-readiness).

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
