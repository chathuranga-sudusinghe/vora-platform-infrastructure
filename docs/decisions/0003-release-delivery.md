# 0003: Release delivery and approval

**Status:** Proposed. Release automation with human approval is an approved direction.

## Context

Deployment should be automatic but must not change AWS without an informed human decision. Workflow output becomes public with the repository.

## Decision

- Pull requests run offline checks only.
- A published stable release on `main` starts deployment. A person publishes it, because events created with the workflow's `GITHUB_TOKEN` do not start release workflows.
- The plan job saves the plan to private storage and publishes only a digest and resource counts.
- A GitHub environment requires approval. Administrator bypass is disabled.
- The deploy job applies the approved plan after checking its digest, one deployment at a time.
- Verification follows every deployment. Failure raises an alert and does not trigger automatic destruction or rollback.

## Consequences

- Publishing a release and approving its plan are two separate decisions.
- With one maintainer, the same person may make both. Independent human review of the release candidate happens first, and self-review prevention stays off until a second approver exists.
- The approval gate needs a public repository on the current plan types, so deployment waits for publication.

## Alternatives

Applying on merge gives no approval of the final plan. Uploading plans as workflow artifacts could disclose sensitive data. A manual-only process does not meet the automation goal.
