<h1 align="center">V O R A</h1>

<p align="center">
  <strong>VORA Platform Infrastructure</strong><br>
  Cloud Engineering · Infrastructure as Code · Secure Delivery · Automation
</p>

VORA Platform Infrastructure is the shared AWS and Terraform foundation for current and future VORA projects. It starts with secure Terraform state storage and automated quality checks. Approved delivery and monitoring follow in later phases of the planned `v1.0.0` release.

> **No AWS resources are deployed from this repository.** The Terraform bootstrap is implemented as code and tested with a mock provider. It has not been run against AWS.
>
> The CI workflow passed on GitHub for [pull request #8](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/8).

## Contents

- [Overview](#overview) and [implemented capabilities](#implemented-capabilities)
- [Architecture](#architecture), [ownership and reuse](#infrastructure-ownership-and-reuse) and [Terraform state management](#terraform-state-management)
- [Security, identity and human oversight](#security-identity-and-human-oversight)
- [AWS deployment and CI/CD](#aws-deployment-and-cicd) and [monitoring and reliability](#monitoring-and-operational-reliability)
- [Testing and validation](#testing-and-validation)
- [Technology stack and repository layout](#technology-stack-and-repository-layout) and [local setup](#local-setup)
- [Current limitations](#current-limitations), [roadmap](#roadmap) and [engineering and governance](#engineering-and-governance)
- [Documentation](#documentation), [About VORA](#about-vora), [contributing](#contributing) and [license](#license)

## Overview

Each VORA project needs somewhere safe to keep Terraform state, a way to reach AWS without stored keys, and a controlled path to deployment. This repository provides those once, so projects can share them and still keep separate state, roles and secrets.

| Status | Scope |
| --- | --- |
| Implemented | Terraform code for state and plan storage, account checks, GitHub OIDC, pipeline roles and secrets access, a GitHub Actions workflow for continuous integration, and required status checks on `dev` and `main` |
| Validated offline | Formatting, configuration validation, mock-provider tests, runbook tests and security scans. See [testing](#testing-and-validation). |
| Planned for `v1.0.0` | Release pipeline, audit, alerts and drift detection |
| Deployed | Nothing |

## Implemented capabilities

- **Reusable configuration.** Account, Region, project, environment and bucket prefix are validated inputs. The account has no default, and the Region defaults to `ap-south-1`.
- **Account safeguards.** The provider and the generated backend settings accept only credentials for the approved account, and a precondition on the bucket checks the active credentials again.
- **Protected state storage.** One S3 bucket with versioning, encryption, blocked public access and TLS-only access. Its name is reserved to the account. Terraform refuses plans that would destroy it, which does not stop deletion through AWS directly.
- **Access without stored keys.** GitHub signs in with short-lived tokens. Separate plan and deploy roles trust one exact repository and environment, and a permission boundary limits both.
- **Private plans.** Saved plans go to their own private bucket and [expire after a short time](infra/terraform/bootstrap/README.md#inputs), seven days by default.
- **State locking.** Backend settings use S3 native lock files.
- **Fresh bootstrap.** The stack starts with local state. Moving that state to S3 is a separate, Owner-authorized step.
- **Quality gates.** A read-only workflow checks Terraform on two versions, the runbook, workflows, secrets and security settings. One final check fails unless all of them pass.

## Architecture

The diagram shows the `v1.0.0` target. Solid boxes are implemented as code, and dashed boxes are planned.

```mermaid
flowchart TD
    Owner["Repository Owner<br/>temporary credentials"] --> Bootstrap["bootstrap stack"]
    Bootstrap --> State["S3 state bucket"]
    Bootstrap -.-> Audit["Audit trail<br/>and alerts"]
    Bootstrap --> Identity["GitHub OIDC provider<br/>and pipeline roles"]
    Identity -.-> Pipeline["Approved release pipeline"]
    Pipeline -.-> Platform["platform stack<br/>release record, then services"]
    Pipeline -.-> State
    Projects["VORA projects<br/>own roles and workloads"] -.-> State

    classDef planned stroke-dasharray: 5 5
    class Audit,Pipeline,Platform,Projects planned
```

The Owner applies `bootstrap`, so the pipeline cannot change its own permissions, the audit trail or its alerts. The [architecture](docs/architecture.md) covers boundaries, delivery and implementation phases.

## Infrastructure ownership and reuse

| Owner | Responsible for |
| --- | --- |
| This repository | State and plan storage, the OIDC provider and pipeline roles, and later audit, alerts and shared modules |
| Each VORA project | Its workloads, roles, secrets, state contents and costs |

To use the bootstrap in another account or Region, change its [inputs](infra/terraform/bootstrap/README.md#inputs). Shared modules are added when a second stack or project needs the same capability.

Each project chooses its own Terraform and provider versions, within the constraints of the modules it uses. The platform has its own release cycle. See [versions and releases](docs/architecture.md#versions-and-releases).

## Terraform state management

Every stack has its own state key:

```text
<project>/<environment>/<stack>/terraform.tfstate
```

The bootstrap stack uses `platform/shared/bootstrap/terraform.tfstate`. Separate keys keep state files apart. Restricting each project's access to its own prefix depends on the planned IAM roles.

```mermaid
flowchart LR
    Local["Fresh local state"] --> Create["Owner creates<br/>state bucket"]
    Create --> Verify["Verify controls"]
    Verify --> Gate{"Migration<br/>authorized?"}
    Gate -->|Yes| Remote["Move new state to S3<br/>with native locking"]
    Gate -->|No| Keep["Keep local state"]
```

State from the retired AWS account is never reused or migrated. The [bootstrap guide](infra/terraform/bootstrap/README.md) has the full procedure.

## Security, identity and human oversight

| Control | Status |
| --- | --- |
| State encryption, versioning, public access blocks and TLS-only access | Implemented as code |
| Protection against destroying the state bucket through Terraform | Implemented as code. AWS permissions are not yet restricted. |
| Checks that credentials belong to the approved AWS account | Implemented as code |
| Read-only CI without AWS credentials, with pinned actions and tools | Implemented. [Passed on GitHub](docs/evidence/issue-7.md#issue-7-integrated-implementation) for the first pull request. |
| GitHub OIDC, temporary credentials, least-privilege roles and a permission boundary | Implemented as code |
| Secrets Manager access separated by project and environment | Implemented as code |
| Human approval of the exact deployment plan | Planned |

The Owner controls merges, releases, AWS access and deployment. AI tools assist with engineering under [AGENTS.md](AGENTS.md) and receive no AWS credentials. See [security](docs/security.md) for threats, controls and incident handling. Report vulnerabilities through the private [security policy](https://github.com/chathuranga-sudusinghe/.github/blob/main/SECURITY.md), and never include credentials, state or plans in an issue.

## AWS deployment and CI/CD

The [CI workflow](.github/workflows/ci.yml) runs on feature branch pushes and on pull requests to `dev` and `main`. It has no AWS access. See [continuous integration](docs/architecture.md#continuous-integration) for its checks and limits.

There is no deployment pipeline yet. In the planned design, a stable release creates a plan, and a person approves that exact plan before it is applied. See the [delivery design](docs/architecture.md#delivery).

## Monitoring and operational reliability

Bucket versioning supports state recovery, and native locking prevents concurrent state changes. Both still need verification in AWS. A tested state restore is required before other stacks rely on the bucket. The [bootstrap guide](infra/terraform/bootstrap/README.md#9-run-an-isolated-restore-drill) describes the restore drill.

CloudTrail audit logs, alerts and scheduled drift detection are planned. The Owner manages the account budget and cost alerts by hand. See [operations](docs/architecture.md#operations).

## Testing and validation

The [mock-provider tests](infra/terraform/bootstrap/README.md#controls) need no AWS credentials. They check the bucket controls, names, state keys, backend settings, trust policies and role permissions, and confirm that invalid inputs and the wrong account are rejected. They pass locally on Terraform 1.17.3. CI also runs them on 1.11.0, the minimum version. That result is [pending](docs/evidence/issue-13.md) for the identity and plan storage tests.

The [CI regression tests](tests/ci/test_ci.py) check the Terraform test rules and the quality gate with synthetic input.

The [runbook tests](infra/terraform/bootstrap/tests/runbook/test_runbook.py) run the commands of the bootstrap guide with synthetic state and stand-ins for `aws` and `terraform`.

These tests check the configuration and the procedure. They do not prove how AWS behaves, so the first deployment needs its own verification. The bootstrap guide lists [how each control was checked](infra/terraform/bootstrap/README.md#controls), and the adoption record holds the [test evidence](docs/evidence/issue-7.md#issue-7-integrated-implementation). Run the checks with the commands in [local setup](#local-setup).

## Technology stack and repository layout

| Technology | Use |
| --- | --- |
| [Terraform](https://developer.hashicorp.com/terraform) | Infrastructure as code and tests. [versions.tf](infra/terraform/bootstrap/versions.tf) sets the supported versions. |
| [AWS provider](https://registry.terraform.io/providers/hashicorp/aws/latest) | AWS resources, pinned by the [lock file](infra/terraform/bootstrap/.terraform.lock.hcl) |
| Amazon S3 | State storage and locking |
| [GitHub Actions](.github/workflows/ci.yml) | Continuous integration |
| Gitleaks, Trivy, actionlint and ShellCheck | [Security and workflow checks](docs/references.md#tool-versions) |
| GitHub OIDC and AWS IAM | Pipeline access, implemented as code |
| CloudTrail | Planned |

| Path | Purpose |
| --- | --- |
| [`.github/workflows/`](.github/workflows/ci.yml) | CI workflow |
| [`infra/terraform/`](infra/terraform/README.md) | Terraform guide, test rules and local validation |
| [`infra/terraform/bootstrap/`](infra/terraform/bootstrap/README.md) | State storage stack, mock-provider tests and [runbook tests](infra/terraform/bootstrap/tests/runbook/test_runbook.py) |
| [`tests/ci/`](tests/ci/terraform_checks.py) | Terraform checks used by CI and locally, and their [regression tests](tests/ci/test_ci.py) |
| [`docs/`](docs/architecture.md) | Architecture, security, decisions, roadmap and references |
| [`.trivyignore.yaml`](.trivyignore.yaml) | [Accepted scan findings](docs/adoption.md#accepted-scan-findings) with an expiry date |
| [`AGENTS.md`](AGENTS.md) | Instructions for AI-assisted work |

## Local setup

Install Git and a [supported Terraform version](infra/terraform/bootstrap/versions.tf). The other checks need more [development tools](docs/references.md#local-development-tools). Use a fresh clone, so that no earlier state or backend settings are present. From the repository root, check the formatting:

```bash
terraform fmt -check -recursive infra/terraform
```

Then validate and test the stack. The first command downloads the locked AWS provider from the Terraform Registry.

```bash
cd infra/terraform/bootstrap
terraform init -backend=false -lockfile=readonly -input=false
terraform validate
terraform test
```

These commands create no AWS resources. The [Terraform guide](infra/terraform/README.md#checks) lists the other CI checks. Only the Owner runs the [bootstrap procedure](infra/terraform/bootstrap/README.md#bootstrap-procedure).

## Current limitations

- The bootstrap has not been run in AWS. Migration, locking and restore steps are documented but untested.
- Blocking a merge when a check fails is [verified on `dev`](docs/adoption.md#enforcement-results). On `main` the rule is active but not yet tested.
- Two security scan findings on two buckets are [accepted until 2027-06-30](docs/adoption.md#accepted-scan-findings).
- No deployment pipeline exists yet, and the pipeline roles have not been created in AWS.
- State and saved plans use S3-managed encryption keys. Customer-managed keys are not configured.
- One AWS account will hold every environment at first, which limits isolation between them.
- Only the standard AWS partition is supported.

## Roadmap

`v1.0.0` is the only planned release. The repository has been [public since 2026-12-24](docs/adoption.md#publication-readiness). The remaining phases cover AWS bootstrap, the release pipeline and operations. See the [implementation phases](docs/architecture.md#implementation-phases).

Networking, containers, Kubernetes, AI/ML infrastructure and multi-account support are [possible future enhancements](docs/roadmap.md#future-enhancements) with no assigned version.

## Engineering and governance

| Framework | Adoption status | Approved version |
| --- | --- | --- |
| [Central repository governance](https://github.com/chathuranga-sudusinghe/.github) | In effect since 2026-12-27 | v1.4.0 |
| [AI Agent Governance Framework](https://github.com/chathuranga-sudusinghe/ai-agent-governance-framework) | In effect since 2026-12-27. Tool path verification pending. | v3.3.0 |
| [AI/ML Engineering Framework](https://github.com/chathuranga-sudusinghe/ai-ml-engineering-framework) | Voluntary, limited scope | v3.0.0 |

- **Review policy:** this is a solo project. A different AI tool reviews every change, checks must pass, and the Owner approves. Human review is optional. See the [review policy](docs/adoption.md#review-policy).
- **Adoption record:** the [adoption record](docs/adoption.md) holds exact commits, the [activation record](docs/adoption.md#activation-record), remaining checks and [test evidence](docs/adoption.md#test-evidence).
- **Agent instructions:** AI-assisted work follows [AGENTS.md](AGENTS.md).

The private VORA Company Operating System is the company-level authority. This repository implements platform infrastructure and does not define company policy. The [reference register](docs/references.md) lists the standards used as guidance. No certification is claimed.

## Documentation

| Document | Content |
| --- | --- |
| [Architecture](docs/architecture.md) | Boundaries, state, delivery, operations and implementation phases |
| [Security](docs/security.md) | Threats, controls, incident handling and publication gate |
| [Decisions](docs/decisions/README.md) | Architecture decisions and their status |
| [Roadmap](docs/roadmap.md) | `v1.0.0` and possible future enhancements |
| [References](docs/references.md) | Standards and technical sources |
| [Adoption record](docs/adoption.md) | Framework versions, review policy, controls and test evidence |
| [Terraform](infra/terraform/README.md) | Stacks, rules and checks |
| [Bootstrap](infra/terraform/bootstrap/README.md) | Inputs, controls and bootstrap procedure |

## About VORA

VORA is an independent engineering portfolio brand created by [Chathuranga Sudusinghe](https://github.com/chathuranga-sudusinghe), focusing on applied AI, machine learning and production-oriented software engineering. It is not a registered company or commercial entity.

Business environments and organizational scenarios in VORA projects are simulated for engineering and demonstration. The software and infrastructure code are real engineering work.

## Contributing

Work starts from a GitHub issue, uses a `<type>/issue-<number>-<topic>` branch and targets `dev`. `main` holds stable releases. External contributions are not accepted at this stage.

## License

Copyright 2026 Chathuranga Sudusinghe.

Original material in this repository is licensed under the [Apache License 2.0](LICENSE). See [NOTICE](NOTICE) for attribution. Terraform, the AWS provider and other third-party material keep their own licenses. The license does not grant rights to the VORA name or branding beyond the customary use described in its section 6.
