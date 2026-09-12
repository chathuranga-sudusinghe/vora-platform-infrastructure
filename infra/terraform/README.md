# Shared Terraform Infrastructure

This directory contains Terraform configuration for company-level Vora platform
infrastructure in AWS account `543828674554`, primarily in `ap-south-1`.

## Boundaries

Shared platform infrastructure includes the Terraform state bucket,
platform/bootstrap state, and future shared account-level capabilities.
Application repositories such as OIAP and EDIP remain responsible for their own
roles, workloads, runtime infrastructure, state prefixes, and prefix-scoped
permissions.

The account-level GitHub OpenID Connect (OIDC) provider for
`token.actions.githubusercontent.com` already exists as shared infrastructure.
This bootstrap neither creates nor imports it. Future configurations may
reference its existing ARN:

```text
arn:aws:iam::543828674554:oidc-provider/token.actions.githubusercontent.com
```

See [`bootstrap/README.md`](bootstrap/README.md) for bootstrap and migration
instructions.

