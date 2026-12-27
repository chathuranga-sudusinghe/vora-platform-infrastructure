<h1 align="center">V O R A</h1>

<p align="center">
  <strong>VORA Platform Infrastructure</strong><br>
  Cloud Engineering · Infrastructure as Code · Secure Delivery · Automation
</p>

VORA Platform Infrastructure is the shared AWS and Terraform foundation for current and future VORA projects. It provides secure Terraform state storage, automated quality checks, a release pipeline with human approval, audit logging and alerts. The stable release is planned as `v1.0.0`.

> **Deployed as an early release.** The `bootstrap`, `audit` and `platform` stacks run in AWS since 2026-12-27, with release `v0.1.0`. See the [evidence](docs/evidence/issue-13.md#first-release-evidence).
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
| Implemented | Terraform code for state and plan storage, account checks, GitHub OIDC, pipeline roles, secrets access, audit logging and alerts. GitHub Actions workflows for continuous integration, releases and drift detection, and required status checks on `dev` and `main` |
| Validated offline | Formatting, configuration validation, mock-provider tests, pipeline tests, runbook tests and security scans. See [testing](#testing-and-validation). |
| Deployed | The `bootstrap` stack, and `audit` and `platform` with the early release [`v0.1.0`](docs/evidence/issue-13.md#first-release-evidence), 2026-12-27 |
| Tested in AWS | [State recovery](docs/evidence/issue-13.md#aws-bootstrap-evidence), and [approved, rejected, failed and recovered runs, alerts and drift detection](docs/evidence/issue-13.md#first-release-evidence) |
| Planned for `v1.0.0` | The stable release, after its [review and approval](docs/architecture.md#implementation-phases) |

## Implemented capabilities

- **Reusable configuration.** Account, Region, project, environment and bucket prefix are validated inputs. The account has no default, and the Region defaults to `ap-south-1`.
- **Account safeguards.** The provider and the generated backend settings accept only credentials for the approved account, and a precondition on the bucket checks the active credentials again.
- **Protected state storage.** One S3 bucket with versioning, encryption, blocked public access and TLS-only access. Its name is reserved to the account. Terraform refuses plans that would destroy it, which does not stop deletion through AWS directly.
- **Access without stored keys.** GitHub signs in with short-lived tokens. Separate plan, audit and deploy roles each trust one exact repository and environment, and each has its own permission boundary.
- **Private plans.** Saved plans go to their own private bucket and [expire after a short time](infra/terraform/bootstrap/README.md#inputs), seven days by default.
- **Release pipeline.** A published release is planned, approved by the Owner, applied from that exact plan and verified. The Owner reads the plan, in a private message or, for `audit`, in the private plan bucket. Then the Owner compares one short code and approves. After a failure, the pipeline stops and never [rolls back](infra/terraform/bootstrap/README.md#return-to-an-earlier-version) by itself.
- **Audit and alerts.** A CloudTrail trail for every Region, a protected log bucket, and email alerts for root activity, role use and changes to security controls. A separate role and approval protect them.
- **Drift detection.** A daily read-only check compares AWS with the deployed release. It never corrects anything.
- **State locking.** Backend settings use S3 native lock files.
- **Fresh bootstrap.** The stack starts with local state. Moving that state to S3 is a separate, Owner-authorized step.
- **Quality gates.** A read-only workflow checks Terraform on two versions, the runbook, workflows, secrets and security settings. One final check fails unless all of them pass.

## Architecture

The diagram shows the `v1.0.0` target. Solid boxes are implemented as code, and dashed boxes belong to later projects.

```mermaid
flowchart TD
    Owner["Repository Owner<br/>temporary credentials"] --> Bootstrap["bootstrap stack"]
    Bootstrap --> State["S3 state bucket"]
    Bootstrap --> Identity["GitHub OIDC provider<br/>and pipeline roles"]
    Identity --> Pipeline["Release pipeline<br/>Owner approves each plan"]
    Pipeline -->|first| Audit["audit stack<br/>trail and alerts"]
    Pipeline -->|then| Platform["platform stack<br/>release record, then services"]
    Pipeline --> State
    Audit -.->|watches| Platform
    Projects["VORA projects<br/>own roles and workloads"] -.-> State

    classDef planned stroke-dasharray: 5 5
    class Projects planned
```

The Owner applies `bootstrap`, so the pipeline cannot change its own permissions. Audit and platform have separate roles and approvals, so the role that deploys `platform` cannot change what watches it. The [architecture](docs/architecture.md) covers boundaries, delivery and implementation phases.

## Infrastructure ownership and reuse

| Owner | Responsible for |
| --- | --- |
| This repository | State and plan storage, the OIDC provider and pipeline roles, audit logging, alerts, and later shared modules |
| Each VORA project | Its workloads, roles, secrets, state contents and costs |

To use the bootstrap in another account or Region, change its [inputs](infra/terraform/bootstrap/README.md#inputs). Shared modules are added when a second stack or project needs the same capability.

Each project chooses its own Terraform and provider versions, within the constraints of the modules it uses. The platform has its own release cycle. See [versions and releases](docs/architecture.md#versions-and-releases).

## Terraform state management

Every stack has its own state key:

```text
<project>/<environment>/<stack>/terraform.tfstate
```

The bootstrap stack uses `platform/shared/bootstrap/terraform.tfstate`. Separate keys keep state files apart. The pipeline roles can read only the state of their own stacks. Each project creates its own role with the same limit.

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
| State encryption, versioning, public access blocks and TLS-only access | Deployed |
| Protection against destroying the state bucket through Terraform | Deployed. The [permission boundaries](infra/terraform/bootstrap/README.md#controls) also stop the pipeline roles from changing or deleting the bucket. The Owner keeps the permission to delete it. |
| Checks that credentials belong to the approved AWS account | Implemented as code |
| Read-only CI without AWS credentials, with pinned actions and tools | Implemented. [Passed on GitHub](docs/evidence/issue-7.md#issue-7-integrated-implementation) for the first pull request. |
| GitHub OIDC, temporary credentials, least-privilege roles and permission boundaries | Deployed and used by the first release |
| Secrets Manager access separated by project and environment | Implemented as code |
| Human approval of the exact deployment plan, bound by object version and digest | Deployed. An approval and a rejection are [tested](docs/evidence/issue-13.md#first-release-evidence). |
| Audit trail, protected logs and security alerts | Deployed. Log delivery and alerts are [tested](docs/evidence/issue-13.md#first-release-evidence). |

The Owner controls merges, releases, AWS access and deployment. AI tools assist with engineering under [AGENTS.md](AGENTS.md) and receive no AWS credentials. See [security](docs/security.md) for threats, controls and incident handling. Report vulnerabilities through the private [security policy](https://github.com/chathuranga-sudusinghe/.github/blob/main/SECURITY.md), and never include credentials, state or plans in an issue.

## AWS deployment and CI/CD

The [CI workflow](.github/workflows/ci.yml) runs on feature branch pushes and on pull requests to `dev` and `main`. It has no AWS access. See [continuous integration](docs/architecture.md#continuous-integration) for its checks and limits.

The [release workflow](.github/workflows/release.yml) starts when the Owner publishes a stable release. It creates a plan, waits for the Owner's approval, applies that exact plan and checks the result. It deploys `audit` first and `platform` after log delivery is confirmed. The Owner set up its [GitHub access](infra/terraform/bootstrap/README.md#github-access) on 2026-12-27. See the [delivery design](docs/architecture.md#delivery).

## Monitoring and operational reliability

Bucket versioning supports state recovery, and native locking prevents concurrent state changes. Both were [verified in AWS](docs/evidence/issue-13.md#aws-bootstrap-evidence), with a restore drill on an isolated state. The [bootstrap guide](infra/terraform/bootstrap/README.md#9-run-an-isolated-restore-drill) describes the drill.

CloudTrail audit logs and [alerts](docs/security.md#monitoring-and-incidents) are active in AWS since 2026-12-27. The [drift check](.github/workflows/drift.yml) is scheduled daily. Runs started by hand [detected a test drift](docs/evidence/issue-13.md#first-release-evidence), and the first scheduled run is not recorded yet. The Owner manages the account budget and cost alerts by hand. See [operations](docs/architecture.md#operations).

## Testing and validation

The [mock-provider tests](infra/terraform/bootstrap/README.md#controls) need no AWS credentials. They check the bucket controls, names, state keys, backend settings, trust policies and role permissions, and confirm that invalid inputs and the wrong account are rejected. They pass locally on Terraform 1.17.3. CI also runs them on 1.11.0, the minimum version. See the [evidence](docs/evidence/issue-13.md).

The [CI regression tests](tests/ci/test_ci.py) check the Terraform test rules and the quality gate with synthetic input. The [pipeline tests](tests/ci/test_pipeline.py) run with them and check the release and drift workflows with stand-ins for `aws` and `terraform`.

The [runbook tests](infra/terraform/bootstrap/tests/runbook/test_runbook.py) run the commands of the bootstrap guide with synthetic state and stand-ins for `aws` and `terraform`.

These tests check the configuration and the procedure. They do not prove how AWS behaves, so the first deployment needs its own verification. The bootstrap guide lists [how each control was checked](infra/terraform/bootstrap/README.md#controls), and the adoption record holds the [test evidence](docs/evidence/issue-7.md#issue-7-integrated-implementation). Run the checks with the commands in [local setup](#local-setup).

## Technology stack and repository layout

| Technology | Use |
| --- | --- |
| [Terraform](https://developer.hashicorp.com/terraform) | Infrastructure as code and tests. [versions.tf](infra/terraform/bootstrap/versions.tf) sets the supported versions. |
| [AWS provider](https://registry.terraform.io/providers/hashicorp/aws/latest) | AWS resources, pinned by the [lock file](infra/terraform/bootstrap/.terraform.lock.hcl) |
| Amazon S3 | State storage and locking |
| [GitHub Actions](.github/workflows/) | Continuous integration, releases and drift detection |
| Gitleaks, Trivy, actionlint and ShellCheck | [Security and workflow checks](docs/references.md#tool-versions) |
| GitHub OIDC and AWS IAM | Pipeline access, implemented as code |
| CloudTrail, EventBridge and Amazon SNS | Audit logs and alerts, implemented as code |
| Systems Manager Parameter Store | Record of the deployed release, implemented as code |

| Path | Purpose |
| --- | --- |
| [`.github/workflows/`](.github/workflows/) | CI, release and drift workflows |
| [`infra/terraform/`](infra/terraform/README.md) | Terraform guide, test rules and local validation |
| [`infra/terraform/bootstrap/`](infra/terraform/bootstrap/README.md) | State storage stack, mock-provider tests and [runbook tests](infra/terraform/bootstrap/tests/runbook/test_runbook.py) |
| [`infra/terraform/audit/`](infra/terraform/audit/) and [`platform/`](infra/terraform/platform/) | Stacks that the pipeline deploys |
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

- The recovery steps for an abandoned lock and for a resource that was created halfway are tested offline only.
- Blocking a merge when a check fails is [verified on `dev`](docs/adoption.md#enforcement-results). On `main` the same rule is active but not tested, which the Owner accepted.
- Nine security scan findings on eight resources are [accepted until 2027-06-30](docs/adoption.md#accepted-scan-findings).
- No job from another branch has tried to use a pipeline role, so that denial is not tested. It rests on the settings of the GitHub environments and the trust policies, which were read back or reviewed.
- The audit role could [weaken audit settings](docs/security.md#limits-of-the-audit-role). Its approval and alerts are the protection.
- State and saved plans use S3-managed encryption keys. Customer-managed keys are not configured.
- One AWS account will hold every environment at first, which limits isolation between them.
- Only the standard AWS partition is supported.

## Roadmap

`v1.0.0` is the planned stable release. The early release `v0.1.0` tested the pipeline first. The repository has been [public since 2026-12-24](docs/adoption.md#publication-readiness). The remaining work is the stable release. See the [implementation phases](docs/architecture.md#implementation-phases).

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
