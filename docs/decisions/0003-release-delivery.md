# 0003: Release delivery and approval

**Status:** Proposed. Release automation with human approval is an approved direction.

## Context

Deployment should be automatic but must not change AWS without an informed human decision. Workflow output becomes public with the repository.

## Decision

- Pull requests run offline checks only.
- A published stable release on `main` starts deployment. A person publishes it, because [events created with the workflow's `GITHUB_TOKEN`](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) do not start release workflows.
- The plan job saves the plan to private storage and publishes only a digest and resource counts.
- A [GitHub environment](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) requires approval. [Administrator bypass](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/review-deployments) is disabled.
- The deploy job applies the approved plan after checking its digest, [one deployment at a time](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency).
- Verification follows every deployment. Failure raises an alert and does not trigger automatic destruction or rollback.

## Consequences

- Publishing a release and approving its plan are two separate decisions.
- With one maintainer, the same person may make both. The release candidate is reviewed first under the [review policy](../adoption.md#review-policy), and self-review prevention stays off until a second approver exists.
- The approval gate needs a public repository on the current plan types, so deployment waits for publication.

## Alternatives

Applying on merge gives no approval of the final plan. Uploading plans as workflow artifacts could disclose [sensitive data](https://developer.hashicorp.com/terraform/cli/commands/plan). A manual-only process does not meet the automation goal.
