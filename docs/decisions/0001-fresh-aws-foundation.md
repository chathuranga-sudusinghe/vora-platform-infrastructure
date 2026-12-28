# 0001: Fresh AWS foundation

**Status:** Accepted, 2026-12-22. Free Plan decision changed by the Owner, 2026-12-25.

## Context

The previous AWS account is inactive, but code still contains its identifiers. VORA needs a foundation that is not tied to one account.

## Decision

- Build in a new AWS account, starting in `ap-south-1`. Do not migrate old state or resources.
- Remove retired values from current code and documentation. Preserve Git history, subject to the publication review.
- Design for several accounts and start with one.
- Support both the [Free Plan](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html) and paid plans. The Owner upgrades before the Free Plan or its credits end. The earlier decision limited the Free Plan to exploration.

## Consequences

- There is no migration risk, and the platform must be bootstrapped again.
- One account gives [weaker separation](https://docs.aws.amazon.com/whitepapers/latest/organizing-your-aws-environment/organizing-your-aws-environment.html) between environments until a [multi-account architecture](../roadmap.md#future-enhancements) is approved.
- Published history contains the retired account ID, which was [accepted before publication](../adoption.md#publication-readiness).

## Alternatives

Migrating old state was rejected because the account is inactive. Rewriting history was rejected because it would remove genuine engineering records.
