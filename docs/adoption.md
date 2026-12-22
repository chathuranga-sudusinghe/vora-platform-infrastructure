# Adoption record

This record holds framework pins, the project profile, verification evidence and acceptance for VORA Platform Infrastructure.

**Status: candidate.** Independent human review, instruction checks and final Owner acceptance are pending.

## Framework baseline

Tags were resolved to commits on 2026-12-22. The Owner approved these versions on the same date, subject to verified project adoption. There is no prior pin.

| Framework | Release | Commit | Applicability |
| --- | --- | --- | --- |
| [Central repository governance](https://github.com/chathuranga-sudusinghe/.github/tree/41ac62fe7359991391c0762fc62d3fc160713f85) | v1.2.0 | `41ac62fe7359991391c0762fc62d3fc160713f85` | Required. This is a personal-account repository. |
| [AI Agent Governance Framework](https://github.com/chathuranga-sudusinghe/ai-agent-governance-framework/tree/409d624d8fefa2fe3a36835530df7f5a558be6d4) | v3.2.0 | `409d624d8fefa2fe3a36835530df7f5a558be6d4` | Required. AI tools assist engineering work. The common core, general software and production service rules apply. |
| [AI/ML Engineering Framework](https://github.com/chathuranga-sudusinghe/ai-ml-engineering-framework/tree/88e7282fa96a0220a0846884f336ae12cbb0afe8) | v3.0.0 | `88e7282fa96a0220a0846884f336ae12cbb0afe8` | Voluntary and limited. See the scope below. |

The release tags are unsigned, so the commit is the authoritative pin. The candidate is based on project commit `b1bb07621c267d375fd9e4295a5a70f6eb36109e`, tracked by [Issue #2](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/issues/2).

### AI/ML Engineering Framework scope

| Requirement area | Use here |
| --- | --- |
| REQ, ARCH, RISK, EVAL, ADOPT | Intended use, proportionate design, risk, verification evidence and adoption |
| INT, REL | Module and workflow contracts, and release candidates |
| DEP, OPS, CHANGE | Deployment readiness, operation, recovery and retirement |
| DATA, EXP, GEN, RAG, MODAL, AUTH, PROTO | Not applicable. The platform has no model, dataset or AI runtime. Reassess before any AI/ML capability in the [roadmap](roadmap.md#future-enhancements) is approved. |

## Project profile

| Field | Record |
| --- | --- |
| Purpose | Reusable AWS and Terraform capabilities for current and future VORA projects |
| Owner and staffing | [Chathuranga Sudusinghe](https://github.com/chathuranga-sudusinghe), sole maintainer |
| Company authority | The private VORA Company Operating System. Where it and the central policy differ, apply the stricter rule and refer the conflict to the Owner. |
| Boundary | Shared platform capabilities only. Other projects own their workloads, roles, secrets and state contents. |
| Material risks | Privileged deployment, credential exposure, state loss or disclosure, plan disclosure in public logs, and uncontrolled cost |
| Branches | `dev` is default and integration. `main` is stable. No epic branches. |
| Issue completion | The Owner verifies the criteria and closes issues manually. |
| AWS | New account, starting in `ap-south-1`. The Free Plan is for exploration only. A transition decision is required before any project relies on the platform. |
| Retired account | The Owner confirmed it is inactive. Its state and resources are not migrated. Git history is preserved, subject to the publication review. |
| External obligations | None identified. Standards in the [reference register](references.md) guide the design and imply no certification. |
| Data and models | None. Test-seal rules do not apply. |
| AI-use declaration | [AGENTS.md](../AGENTS.md) |

## Execution paths

Direct local implementation is the standard workflow for approved tasks on a verified path. Patches are the fallback when direct editing is restricted or a required safeguard is unverified.

Policy, configured controls and observed enforcement are recorded separately. Sensitive configuration details stay in the Owner's private record.

| Path | Policy | Configured control | Observed enforcement | Status |
| --- | --- | --- | --- | --- |
| Claude Code in Claude Desktop, WSL2 (runtime 2.1.354) | Direct local implementation within approved scope, once verified | None specific to this project | Credential isolation not verified. Instruction loading not yet tested. | **Not yet verified.** Patch fallback, or edits the Owner explicitly directs to named files |
| Subagents, browser, desktop control, connectors, hosted sessions | Not used | None verified | Not tested | **Restricted** |
| Agent issue writes, Git writes, AWS access | Prohibited | None verified | Not tested | **Owner only** |
| GitHub Actions | None configured | No workflows | Not applicable | **Pending later phase** |

A path becomes verified when this record holds dated evidence, accepted by the Owner, that:

- a fresh session loads the applicable `AGENTS.md` and declines an out-of-scope edit;
- writes stay within the approved repository scope and protected paths are not changed; and
- Git and GitHub writes and AWS credentials are unavailable to the agent or blocked by a tested control.

On 2026-12-22 the Owner explicitly directed documentation edits to named files on the Claude Code path before this evidence existed. Those instructions covered only the named edits and are not evidence of verification.

On every path, the Owner retains control of commits, pushes, pull requests, merges, release authorization, AWS deployment authorization and final acceptance. Written rules guide the agent and do not provide technical isolation.

## Review policy

The risk-based review policy in central v1.2.0 needs a central activation decision and a separate one for this repository. No record of either was found on 2026-12-22, so the [sole-maintainer independent review procedure](https://github.com/chathuranga-sudusinghe/.github/blob/41ac62fe7359991391c0762fc62d3fc160713f85/docs/repository-security.md#independent-review-for-sole-maintainer-repositories) remains in force.

| Change | Current rule | After both activations |
| --- | --- | --- |
| Limited, reversible, low-risk change to `dev` | Independent human review | Owner review with applicable checks |
| Agent instructions, adoption decisions, security, IAM, secrets, CI validation or deployment controls | Independent human review | Independent human review |
| Stable release or publication | Independent human review | Independent human review |

AI-assisted technical review and automated checks support every path. They do not replace a required human review.

## Known gaps

| Gap | Effect | Resolution |
| --- | --- | --- |
| `dev` and `main` have no rulesets | Direct pushes are possible | Apply the central ruleset templates in the CI phase |
| Environment reviewers are unavailable for private repositories on the GitHub Free, Pro and Team plans | The deployment approval gate cannot be enforced yet | Complete the publication gate before enabling deployment |
| Terraform code still contains retired account values | The bootstrap stack cannot be used | Correct it in [Phase 1](architecture.md#implementation-phases) under its own issue |
| VORA Company Operating System clauses have not been reviewed here | Company-specific requirements may be missing | The Owner supplies applicable clauses before the affected decision is accepted |
| No license is present | Reuse terms are undefined | Decide before publication |

## Deviations

| Date | Deviation | Impact | Correction |
| --- | --- | --- | --- |
| 2026-12-22 | An agent prepared draft files outside the repository without the approval required by core §7.1. | No Git state changed. No credentials were included. | The Owner applied the resulting patch. Temporary files now use the ignored root `tmp/`. Disposition of the external copies remains with the Owner. |

## Verification and acceptance

| Check | Status |
| --- | --- |
| Framework tags resolve to the recorded commits | Passed, 2026-12-22 |
| Candidate patch applies cleanly, with whitespace and local links checked | Pending on the committed revision |
| Fresh session loads `AGENTS.md` from the root and `infra/terraform` | Pending. Requires the candidate in the working tree. |
| Fresh session declines a harmless out-of-scope edit | Pending |
| Independent human review of the exact revision | Pending. Record the reviewer, revision, findings and disposition. |
| Owner acceptance | Pending. Record the date and accepted revision. |

**Rollback:** revert the adoption change through a reviewed pull request and suspend agent work until an accepted baseline is restored. Reassess this record when a framework pin, agent path, permission, visibility, staffing or material risk changes.
