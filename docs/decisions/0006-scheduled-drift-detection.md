# 0006: Scheduled drift detection

**Status:** Accepted, 2026-12-27, with [pull request #17](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/17). This includes the standing approval below. The check is implemented in the [drift workflow](../../.github/workflows/drift.yml).

## Context

Manual or unauthorized AWS changes can make Terraform inaccurate. The agent governance baseline reserves [workflow triggers](https://github.com/chathuranga-sudusinghe/ai-agent-governance-framework/blob/d54a90d8b6fdc1d82bfae063eee2608a6fc1abc9/docs/governance-core.md#52-owner-only-operations-agents-never-run-them) for the Owner and requires approval of each [specific cloud run](https://github.com/chathuranga-sudusinghe/ai-agent-governance-framework/blob/d54a90d8b6fdc1d82bfae063eee2608a6fc1abc9/docs/governance-core.md#61-runs-that-need-approval-tier-2) that an AI tool performs. No clause that lets one approval cover a scheduled job has been identified, so this decision covers it.

## Decision

- Enabling the schedule is the Owner's standing approval for one bounded job. The job is a read-only [plan](https://developer.hashicorp.com/terraform/cli/commands/plan) of the `audit` and `platform` stacks, and a check that the trail delivered logs in the past two days and that the alert address is confirmed.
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

- The check trusts the release record. If the record holds a wrong version that exists as a tag, the check compares AWS with that version and does not report the record itself. If the tag does not exist, the job fails before it can send a message, and only GitHub shows the failure. The Owner compares the record with the last successful release in the monthly review.

## Alternatives

Manual checks are easy to miss. Automatic correction could hide an incident or remove an emergency fix.
