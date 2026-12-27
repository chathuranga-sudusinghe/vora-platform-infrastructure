# 0006: Scheduled drift detection

**Status:** Proposed. The Owner directed a daily read-only check on 2026-12-27, and it is implemented in the [drift workflow](../../.github/workflows/drift.yml). Acceptance, including the standing approval below, is recorded with the approval of the pull request that contains it.

## Context

Manual or unauthorized AWS changes can make Terraform inaccurate. The agent governance baseline reserves [workflow triggers](https://github.com/chathuranga-sudusinghe/ai-agent-governance-framework/blob/a38ceee57d0f743cd92b96d56c3bad8b0152cc07/docs/governance-core.md#52-owner-only-operations-agents-never-run-them) for the Owner and requires approval of each [specific cloud run](https://github.com/chathuranga-sudusinghe/ai-agent-governance-framework/blob/a38ceee57d0f743cd92b96d56c3bad8b0152cc07/docs/governance-core.md#61-runs-that-need-approval-tier-2) that an AI tool performs. No clause that lets one approval cover a scheduled job has been identified, so the Owner decides this here.

## Decision

- Proposed: enabling the schedule is the Owner's standing approval for one bounded job. The job is a read-only [plan](https://developer.hashicorp.com/terraform/cli/commands/plan) of the `audit` and `platform` stacks, and a check that the trail delivered logs in the past two days and that the alert address is confirmed.
- Run it daily with the plan role, which cannot change resources. The role cannot read `bootstrap`, so the Owner checks that stack by hand.
- Compare AWS with the code of the **deployed** release, found through the release record. [Scheduled workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule) run from `dev`, which can hold code that is not released yet.
- Check nothing until the first deployment. A missing release record is accepted only while the `platform` state is missing too.
- Use a normal plan and not a refresh-only plan. It shows only differences from the code, while a refresh-only plan also reports values that AWS sets later, such as a confirmed email subscription.
- Public output shows only the stack and status. Details go to private storage and the private alert channel.
- A person decides whether to correct AWS or update the code through the normal release process.

## Consequences

- The approval ends if the role, scope, trigger or frequency changes, and must be renewed.
- Drift in identity, audit or state controls is treated as a security incident until explained.
- The schedule must be monitored, because a job that stops running also hides drift. GitHub [disables schedules](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule) in a public repository after 60 days without activity. No alert covers this yet, so the monthly review includes it.
- While a release waits between its two approvals, the check can report the part that is already deployed as drift.

## Alternatives

Manual checks are easy to miss. Automatic correction could hide an incident or remove an emergency fix.
