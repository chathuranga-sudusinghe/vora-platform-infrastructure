# 0006: Scheduled drift detection

**Status:** Proposed. Drift detection is an approved direction. The standing schedule needs explicit approval.

## Context

Manual or unauthorized AWS changes can make Terraform inaccurate. The agent governance baseline reserves [workflow triggers](https://github.com/chathuranga-sudusinghe/ai-agent-governance-framework/blob/a38ceee57d0f743cd92b96d56c3bad8b0152cc07/docs/governance-core.md#52-owner-only-operations-agents-never-run-them) for the Owner and requires approval of each [specific cloud run](https://github.com/chathuranga-sudusinghe/ai-agent-governance-framework/blob/a38ceee57d0f743cd92b96d56c3bad8b0152cc07/docs/governance-core.md#61-runs-that-need-approval-tier-2) that an AI tool performs. No clause that lets one approval cover a scheduled job has been identified, so that authorization is still open.

## Decision

- Proposed: enabling the schedule is the Owner's standing approval for one bounded job. The Owner must confirm this before the decision is accepted. The job is a read-only [refresh check](https://developer.hashicorp.com/terraform/cli/commands/plan) of approved stacks.
- Run it daily at first with the plan role. It cannot deploy or change resources. It covers `platform` only, because the role cannot read `bootstrap`. The Owner checks `bootstrap` by hand.
- Public output shows only the stack and status. Details go to private storage and the private alert channel.
- A person decides whether to correct AWS or update the code through the normal release process.

## Consequences

- The approval ends if the role, scope, trigger or frequency changes, and must be renewed.
- Drift in identity, audit or state controls is treated as a security incident until explained.
- The schedule must be monitored, because a job that stops running also hides drift.

## Alternatives

Manual checks are easy to miss. Automatic correction could hide an incident or remove an emergency fix.
