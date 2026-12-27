# 0004: Identity and secrets

**Status:** Accepted, 2026-12-27. The [implementation status](#implementation-status) shows what exists today.

## Context

Long-lived keys in GitHub are hard to protect and rotate. AWS recommends [temporary credentials](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html). Broad trust policies can let another repository or workflow into AWS.

## Decision

- Create one [GitHub OIDC provider](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws) per account in `bootstrap`.
- Use separate plan and deploy roles, each trusted only for its exact repository and environment. Wildcard subjects are not allowed.
- Apply [permission boundaries](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html) to roles created for delivery.
- Give the pipeline roles no access to IAM, audit logs, alerts, secrets or bucket settings. Start with one release record, and add the exact actions and resources of each new service when it is approved.
- Keep secret values in [Secrets Manager](https://docs.aws.amazon.com/secretsmanager/latest/userguide/best-practices.html) under a project and environment path. Do not put values in Terraform state.
- Runtime services read secrets through their own roles. GitHub does not store copies.

## Implementation status

| Part | Status on 2026-12-27 |
| --- | --- |
| OIDC provider, plan and deploy roles, trust policies and permission boundary | Implemented as code and tested offline under [Issue #13](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/issues/13). Created only when the repository is set. |
| Secrets separated by project and environment | One read policy that follows [tags on the role](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_variables.html). Implemented as code and tested offline. No secret exists. Roles that use it must [block caller-set tags](../../infra/terraform/bootstrap/README.md#project-secrets). |
| Subject confirmed from a real token, and denied access in AWS | Pending |

## Consequences

- Each project needs its own role and trust policy. When a project calls a shared workflow, the [OIDC subject](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-with-reusable-workflows) identifies the calling repository.
- Renaming or transferring a repository requires a trust policy check.
- [Write-only values](https://developer.hashicorp.com/terraform/language/manage-sensitive-data) need Terraform 1.11 or later, which is already the minimum version.

## Alternatives

Static access keys were rejected. One shared deploy role was rejected because it joins the access of unrelated projects. Parameter Store can hold non-secret configuration.
