# 0005: Reuse and versioning

**Status:** Accepted, 2026-12-23. This accepts the design. The [implementation status](#implementation-status) shows what exists today.

## Context

The earlier design prohibited module references between repositories. That avoids coupling but makes each project repeat the same work. Projects also differ in their requirements and upgrade at different times, so shared code must not force one set of tools or versions on all of them.

## Decision

**Reuse**

- Provide shared Terraform modules and reusable GitHub Actions workflows from this repository.
- Consumers [pin a full commit SHA](https://developer.hashicorp.com/terraform/language/modules/configuration) and note the matching release version.
- Modules take account, region, environment and tags as inputs, and receive [providers from the caller](https://developer.hashicorp.com/terraform/language/modules/develop/providers).
- Add a module only when a second stack or project needs it. Each module includes an example, tests and an owner.

**Independent projects**

- Each project manages its own configuration, environments, CI/CD, Terraform version, provider versions and lock file. A project that uses a platform module must meet that module's [version constraints](https://developer.hashicorp.com/terraform/language/expressions/version-constraints).
- Each project keeps its own state, permissions and approvals.

**Versions and releases**

- The platform's CI tests specific Terraform versions for this repository only. Projects do not have to use them, and other versions are not claimed as tested. See [versions and releases](../architecture.md#versions-and-releases).
- The platform has its own release cycle. A new Terraform or provider release does not require a platform release.
- Follow [Semantic Versioning](https://semver.org/) for the [documented public API](../roadmap.md#versioning).

## Implementation status

| Capability | Status |
| --- | --- |
| Stack inputs and separate state keys | Used by the deployed bootstrap stack, see the [evidence](../evidence/issue-13.md#aws-bootstrap-evidence) |
| Compatibility testing of this repository | Implemented in CI. Passed locally and [on GitHub](../evidence/issue-7.md#issue-7-integrated-implementation) with Terraform 1.11.0 and 1.17.3. |
| Separate project permissions and approvals | Not used yet. The role of a project is [created with that project](../security.md#identity-and-access). |
| Shared modules | Not implemented. None is needed yet. |
| Reusable workflows with inputs (`workflow_call`) | Future enhancement. Not implemented. |
| Platform releases | Started with [`v0.1.0`](../evidence/issue-13.md#first-release-evidence), 2026-12-27. See the [releases](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/releases). |

## Consequences

- Projects upgrade when they choose, and old versions may remain in use.
- Breaking changes need a major release and migration guide.
- Module constraints limit the versions a project can choose, so they should be no stricter than necessary.
- A project tests the versions it chooses if the platform's CI does not cover them.

## Alternatives

Copying code causes divergence. A private registry adds cost and administration without a current need. Git submodules make updates and review harder. Requiring one Terraform version for every project would tie their upgrades to the platform.
