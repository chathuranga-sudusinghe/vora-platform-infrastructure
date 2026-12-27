# 0004: Identity and secrets

**Status:** Accepted, 2026-12-27. The Owner accepted the change to three roles on the same day, with [pull request #17](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/17). The [implementation status](#implementation-status) shows what exists today.

## Context

Long-lived keys in GitHub are hard to protect and rotate. AWS recommends [temporary credentials](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html). Broad trust policies can let another repository or workflow into AWS.

## Decision

- Create one [GitHub OIDC provider](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws) per account in `bootstrap`.
- Use three pipeline roles: `plan` reads, `audit` applies the audit stack and `deploy` applies the platform stack. Each is trusted only for its exact repository and environment. Wildcard subjects are not allowed.
- Apply [permission boundaries](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html) to roles created for delivery. Each role has its own, so one role's needs never widen the limit of another.
- Give the pipeline roles no access to secrets, log contents or the state and plan bucket settings, and no permission to change IAM. The only IAM action is [`iam:PassRole`](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_passrole.html) of the `audit` role, for one role that only forwards alerts.
- Give the `deploy` role no access to auditing or alerts. Start with one release record, and add the exact actions and resources of each new service when it is approved.
- Let the `plan` role read audit settings, so that an audit plan can exist before its approval. It can also send messages to the alert topic. It changes no resource.
- Keep secret values in [Secrets Manager](https://docs.aws.amazon.com/secretsmanager/latest/userguide/best-practices.html) under a project and environment path. Do not put values in Terraform state.
- Runtime services read secrets through their own roles. GitHub does not store copies.

## Implementation status

| Part | Status on 2026-12-27 |
| --- | --- |
| OIDC provider, three roles, trust policies and three permission boundaries | Deployed under [Issue #13](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/issues/13), see the [evidence](../evidence/issue-13.md#aws-bootstrap-evidence) |
| Role that forwards alerts to the home Region | Deployed with the bootstrap stack. The alert rules of `audit` use it since `v0.1.0`. |
| Secrets separated by project and environment | One read policy that follows [tags on the role](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_variables.html). Implemented as code and tested offline. No secret exists. Roles that use it must [block caller-set tags](../../infra/terraform/bootstrap/README.md#project-secrets). |
| Denied access in AWS | Tested with the policy simulator, see the [evidence](../evidence/issue-13.md#aws-bootstrap-evidence) |
| Subject confirmed from a real token | Confirmed. All three roles accepted the tokens of the [first release](../evidence/issue-13.md#first-release-evidence). |

## Consequences

- The `audit` role is powerful. [ADR 0002](0002-state-and-bootstrap.md#consequences) lists what it can weaken and what protects it.
- Each project needs its own role and trust policy. When a project calls a shared workflow, the [OIDC subject](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-with-reusable-workflows) identifies the calling repository.
- Renaming or transferring a repository requires a trust policy check.
- [Write-only values](https://developer.hashicorp.com/terraform/language/manage-sensitive-data) need Terraform 1.11 or later, which is already the minimum version.

## Alternatives

Static access keys were rejected. One shared deploy role was rejected because it joins the access of unrelated projects. Parameter Store can hold non-secret configuration.
