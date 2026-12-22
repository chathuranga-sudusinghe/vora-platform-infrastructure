# 0001: Fresh AWS foundation

**Status:** Accepted, 2026-12-22

## Context

The previous AWS account is inactive, but code still contains its identifiers. VORA needs a foundation that is not tied to one account.

## Decision

- Build in a new AWS account, starting in `ap-south-1`. Do not migrate old state or resources.
- Remove retired values from current code and documentation. Preserve Git history, subject to the publication review.
- Design for several accounts and start with one.
- Use the Free Plan for exploration only, and decide on the paid plan before long-term reliance.

## Consequences

- There is no migration risk, and the platform must be bootstrapped again.
- One account gives weaker separation between environments until a [multi-account architecture](../roadmap.md#future-enhancements) is approved.
- Published history will contain the retired account ID if the publication review allows it.

## Alternatives

Migrating old state was rejected because the account is inactive. Rewriting history was rejected because it would remove genuine engineering records.
