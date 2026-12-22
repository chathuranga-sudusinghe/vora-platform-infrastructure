# 0005: Reuse and versioning

**Status:** Proposed. Reusable modules and workflows are an approved direction.

## Context

The earlier design prohibited module references between repositories. That avoids coupling but makes each project repeat the same work.

## Decision

- Provide shared Terraform modules and reusable GitHub Actions workflows from this repository.
- Consumers pin a full commit SHA and note the matching release version.
- Modules take account, region, environment and tags as inputs, and receive providers from the caller.
- Follow Semantic Versioning for the [documented public API](../roadmap.md#versioning).
- Add a module only when a second stack or project needs it. Each module includes an example, tests and an owner.

## Consequences

- Projects upgrade when they choose, and old versions may remain in use.
- Breaking changes need a major release and migration guide.
- Consumers keep separate state, roles and approvals.

## Alternatives

Copying code causes divergence. A private registry adds cost and administration without a current need. Git submodules make updates and review harder.
