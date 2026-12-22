# VORA Platform Infrastructure

Reusable AWS and Terraform capabilities for current and future VORA projects, delivered through automated checks and human approval.

> **Status: engineering foundation for v1.0.0.** The architecture is documented. No AWS resources are deployed from the current design, and the existing Terraform code must not be applied. See [implementation phases](docs/architecture.md#implementation-phases).

## What it provides

| Capability | v1.0.0 design |
| --- | --- |
| Terraform state | Encrypted, versioned and locked storage with separate access for each project |
| Identity | GitHub OIDC, temporary credentials and least-privilege roles |
| Delivery | Offline pull request checks, then release-triggered deployment after human approval of the exact plan |
| Operations | Audit logs, deployment verification, drift detection, incident reporting and cost alerts |
| Reuse | Versioned Terraform modules and GitHub Actions workflows |

VORA projects use these capabilities and keep ownership of their own workloads, roles, secrets and state contents. Networking, containers, Kubernetes, AI/ML infrastructure and multi-account support are [possible future enhancements](docs/roadmap.md#future-enhancements).

## Documentation

| Document | Content |
| --- | --- |
| [Architecture](docs/architecture.md) | Boundaries, state, delivery, operations and implementation phases |
| [Security](docs/security.md) | Threats, controls, incident handling and publication gate |
| [Decisions](docs/decisions/README.md) | Architecture decisions and their status |
| [Roadmap](docs/roadmap.md) | v1.0.0 and [possible future enhancements](docs/roadmap.md#future-enhancements) |
| [References](docs/references.md) | Standards and technical sources |
| [Terraform](infra/terraform/README.md) | Code layout and checks |

## Engineering and governance

| Framework | Adoption status | Version |
| --- | --- | --- |
| [Central repository governance](https://github.com/chathuranga-sudusinghe/.github) | Pending final acceptance | v1.2.0 |
| [AI Agent Governance Framework](https://github.com/chathuranga-sudusinghe/ai-agent-governance-framework) | Pending instruction checks and acceptance | v3.2.0 |
| [AI/ML Engineering Framework](https://github.com/chathuranga-sudusinghe/ai-ml-engineering-framework) | Voluntary, limited scope, pending acceptance | v3.0.0 |

The private VORA Company Operating System is the company-level authority. This repository implements platform infrastructure and does not define company policy. The [adoption record](docs/adoption.md) holds exact commits, review status and evidence. AI-assisted work follows [AGENTS.md](AGENTS.md).

## Contributing and security

Work starts from a GitHub issue, uses a `<type>/issue-<number>-<topic>` branch and targets `dev`. `main` holds stable releases. External contributions are not accepted at this stage.

Report vulnerabilities privately through the [security policy](https://github.com/chathuranga-sudusinghe/.github/blob/main/SECURITY.md). Never include credentials, state or plan contents in an issue.

## License

No license is granted yet. Terms will be set before publication.

Maintained by [Chathuranga Sudusinghe](https://github.com/chathuranga-sudusinghe).
