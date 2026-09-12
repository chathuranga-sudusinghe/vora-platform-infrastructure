# Vora Platform Infrastructure

This repository owns shared company-level Vora infrastructure. The
`vora-company-operating-system` repository defines company rules and governance;
this repository implements the shared infrastructure that follows those rules.

## Ownership

This repository owns shared platform capabilities such as:

- shared Terraform state storage;
- platform/bootstrap state; and
- future shared account-level infrastructure.

This repository does **not** own:

- OIAP Terraform roles;
- EDIP Terraform roles;
- application deployment roles;
- application runtime infrastructure; or
- project-specific state paths and permissions.

Application repositories own their project-specific infrastructure and IAM
authorization boundaries. They reuse shared platform services without sharing
access permissions.

## Terraform

Terraform code is under [`infra/terraform`](infra/terraform). The initial
bootstrap creates only the shared remote-state storage platform. It intentionally
uses local state until the shared bucket exists and a deliberate state migration
is performed.

