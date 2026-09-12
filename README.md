# Vora Platform Infrastructure

This is the **canonical implementation repository for shared company-level Vora
infrastructure**. Company-wide rules, governance and decisions live in the
[Vora Company Operating System](https://github.com/vora-technologies/vora-company-operating-system);
this repository implements the shared infrastructure those standards require.

It is not a master infrastructure repository, and it does not own Vora application
infrastructure.

## Governing standards

This repository implements shared platform infrastructure **under** the company standards
below. It does **not** define company-wide policy.

| Standard | Governs |
|---|---|
| [`docs/12-engineering-and-cloud.md`](https://github.com/vora-technologies/vora-company-operating-system/blob/main/docs/12-engineering-and-cloud.md) | Engineering and cloud mechanics: Terraform rules, remote-state requirements, the shared platform ownership boundary, naming and tagging, CI/CD separation, cloud identity, the security baseline |
| [`docs/13-security-and-governance.md`](https://github.com/vora-technologies/vora-company-operating-system/blob/main/docs/13-security-and-governance.md) | Governance: organization and repository ownership, identity and access, who may review and what counts as independent review, sensitive-change governance, audit, break-glass administration, repository lifecycle |
| [`docs/16-decisions-log.md`](https://github.com/vora-technologies/vora-company-operating-system/blob/main/docs/16-decisions-log.md) | Company decision records, including the adoption of those standards and any approved exceptions to them |

Rules of particular relevance here: the shared state platform and ownership boundary,
remote-state requirements including encryption, versioning, locking and isolated access, the
prohibition on `terraform apply` from an ordinary pull request, the requirement for reviewed
plan output and protected approval before a production apply, and the platform tagging
convention this repository applies.

## Authority boundary

| Repository | Authoritative for |
|---|---|
| `vora-company-operating-system` | **What the company-wide rules require.** Policy, governance, standards and company decisions |
| `vora-platform-infrastructure` (this one) | **The current implementation state of shared platform infrastructure** |
| Application repositories | **Their own project-specific implementation state** and project infrastructure |

Where a company-wide rule and this implementation differ, the Company Operating System owns
the rule, this repository owns the current fact, and the difference is recorded and resolved
rather than silently overwritten in either direction.

## Ownership

The principle is **reuse the platform, not the project ownership boundary**:

```text
shared platform
  + isolated project state
  + isolated project IAM roles
  + project-specific access boundaries
  + least privilege
```

This repository owns shared, company-level platform capabilities:

- the shared Terraform remote-state platform;
- platform and bootstrap state;
- the account-level GitHub OIDC provider, where that is centrally owned; and
- future approved shared account-level infrastructure.

It does **not** own:

- OIAP Terraform roles;
- EDIP Terraform roles;
- website Terraform roles;
- application deployment roles;
- application runtime and execution roles;
- project-specific state paths and their permissions;
- application infrastructure; or
- project-specific IAM boundaries.

Application repositories own their project-specific infrastructure and their IAM
authorization boundaries. They **consume** shared platform capabilities without sharing
access: shared storage does not mean shared authorization, and a shared identity provider
does not mean a shared role.

## Relationship, not coupling

The connection between these repositories is **documentary and conceptual**. There are
deliberately no submodules, no package dependencies, no cross-repository Terraform module
references, and no workflow triggers or API calls between them. Reading one tells you where
the other's authority begins; neither depends on the other to build or apply.

## Terraform

Terraform code is under [`infra/terraform`](infra/terraform). The initial bootstrap creates
only the shared remote-state storage platform. It intentionally uses local state until the
shared bucket exists and a deliberate state migration is performed; that arrangement is
temporary by design and is tracked against the company remote-state requirement.

See [`infra/terraform/bootstrap/README.md`](infra/terraform/bootstrap/README.md) for the
bootstrap model, the shared-state layout, the controls applied, and the migration path.
