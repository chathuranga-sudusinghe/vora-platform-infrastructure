# 0004: Identity and secrets

**Status:** Proposed. GitHub OIDC, temporary credentials, least privilege and Secrets Manager are approved directions.

## Context

Long-lived keys in GitHub are hard to protect and rotate. Broad trust policies can let another repository or workflow into AWS.

## Decision

- Create one GitHub OIDC provider per account in `bootstrap`.
- Use separate plan and deploy roles, each trusted only for its exact repository and environment. Wildcard subjects are not allowed.
- Apply permission boundaries to roles created for delivery.
- Keep secret values in Secrets Manager under a project and environment path. Do not put values in Terraform state.
- Runtime services read secrets through their own roles. GitHub does not store copies.

## Consequences

- Each project needs its own role and trust policy. When a project calls a shared workflow, the OIDC subject identifies the calling repository.
- Renaming or transferring a repository requires a trust policy check.
- Write-only values need Terraform 1.11 or later, so the minimum version must rise if they are used.

## Alternatives

Static access keys were rejected. One shared deploy role was rejected because it joins the access of unrelated projects. Parameter Store can hold non-secret configuration.
