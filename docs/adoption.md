# Adoption record

This record holds framework pins, the project profile, verification evidence and acceptance for VORA Platform Infrastructure.

**Status: accepted by the Owner at revision `31c2d4c`, 2026-12-22. Merge requirements are still pending:** independent human review, instruction checks and Owner acceptance of later corrections.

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

On the same date the Owner explicitly authorized direct edits to named files for [Issue #4](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/issues/4). They cover the root README, `LICENSE`, `NOTICE`, the Terraform guides, the bootstrap configuration, examples and tests, and the related architecture, reference, adoption and decision records. The Owner separately approved the provider downloads, the version constraint change and the upgrade to Terraform 1.17.3 and AWS provider 6.75.0. This authorization applies to Issue #4 only. The Claude Code path remains **not yet verified**.

On every path, the Owner retains control of commits, pushes, pull requests, merges, release authorization, AWS deployment authorization and final acceptance. Written rules guide the agent and do not provide technical isolation.

## Review policy

The risk-based review policy in central v1.2.0 needs a central activation decision and a separate one for this repository. No record of either was found on 2026-12-22, so the [sole-maintainer independent review procedure](https://github.com/chathuranga-sudusinghe/.github/blob/41ac62fe7359991391c0762fc62d3fc160713f85/docs/repository-security.md#independent-review-for-sole-maintainer-repositories) remains in force.

| Change | Current rule | After both activations |
| --- | --- | --- |
| Limited, reversible, low-risk change to `dev` | Independent human review | Owner review with applicable checks |
| Agent instructions, adoption decisions, security, IAM, secrets, CI validation or deployment controls | Independent human review | Independent human review |
| Stable release or publication | Independent human review | Independent human review |

AI-assisted technical review and automated checks support every path. They do not replace a required human review.

## Repository controls

**Configured** means a setting is reported or observed. **Verified** means its effect was tested in this repository. Configuration alone is not evidence of enforcement.

The Owner reported four active rulesets on 2026-12-22. The descriptions show the intent of the matching [central templates](https://github.com/chathuranga-sudusinghe/.github/tree/41ac62fe7359991391c0762fc62d3fc160713f85/.github/templates/rulesets). A readback of the saved rules, targets and bypass settings is pending.

| Ruleset | Template intent | Configured | Enforcement verified |
| --- | --- | --- | --- |
| `protected-branch-integrity` | On `dev` and `main`, require pull requests and resolved conversations, and block deletion and force pushes | Active, Owner-reported | Pending |
| `owner-only-branch-updates` | Limit updates of `dev` and `main` to the repository administrator through pull requests | Active, Owner-reported | Pending |
| `release-tag-protection` | Limit tag creation to the repository administrator | Active, Owner-reported | Pending |
| `release-tag-integrity` | Block tag changes and deletion | Active, Owner-reported | Pending |

The central template requires no native approvals, so GitHub may allow a merge without one. Independent human review remains mandatory under the [review policy](#review-policy).

The Owner confirmed the following settings on 2026-12-22. They are Owner-confirmed configuration, not verified enforcement.

| GitHub Actions setting | Owner-confirmed configuration | Enforcement verified |
| --- | --- | --- |
| Actions and reusable workflows | Allowed | Pending |
| Full-length commit SHA pinning for actions | Required | Pending |
| Default workflow token permissions | Read-only | Pending |
| Pull request creation and approval by Actions | Disabled | Pending |
| Fork pull request workflows | Disabled for now | Pending |
| Access from the Owner's other eligible repositories | Allowed | Pending |

| Advanced Security setting | Owner-confirmed configuration | Operation verified |
| --- | --- | --- |
| Dependency graph | Enabled | Pending |
| Automatic dependency submission | Enabled, standard GitHub runner | Pending |
| Dependabot alerts and malware alerts | Enabled | Pending |
| Dependabot security updates and grouped security updates | Enabled | Pending |
| Dependabot version updates | Not configured | Not applicable |
| Secret scanning, push protection and private vulnerability reporting | Pending publication | Pending publication |

Required CI status checks are pending because the repository has no workflow files yet.

## Known gaps

| Gap | Effect | Resolution |
| --- | --- | --- |
| Ruleset enforcement is not verified, and no CI checks are required | A misconfigured rule or failing change may go unnoticed | Read back and test the rules, then add required checks in [Phase 2](architecture.md#implementation-phases) |
| Environment reviewers are unavailable for private repositories on the GitHub Free, Pro and Team plans | The deployment approval gate cannot be enforced yet | Complete the publication gate before enabling deployment |
| The bootstrap stack has not been run in AWS. Issue #4 removed the retired account values from active Terraform files, and [offline checks](#issue-4-validation-evidence) passed locally on 2026-12-22. | Control behavior, account rejection, locking, state migration and recovery are unverified | Complete the owner cleanup of ignored local files, then verify in the [AWS bootstrap phase](architecture.md#implementation-phases) |
| The minimum supported Terraform version, 1.11, has not been tested | A feature missing from 1.11 may go unnoticed | Test it in the CI phase ([Phase 2](architecture.md#implementation-phases)) |
| VORA Company Operating System clauses have not been reviewed here | Company-specific requirements may be missing | The Owner supplies applicable clauses before the affected decision is accepted |
| The publication rights review is pending. Issue #4 added the Apache License 2.0 and `NOTICE`. | Rights in the published material are not yet confirmed | Complete the [publication gate](security.md#publication-gate) |

## Deviations

| Date | Deviation | Impact | Correction |
| --- | --- | --- | --- |
| 2026-12-22 | An agent prepared draft files outside the repository without the approval required by core §7.1. | No Git state changed. No credentials were included. | The Owner applied the resulting patch. Temporary files now use the ignored root `tmp/`. Disposition of the external copies remains with the Owner. |

## Verification and acceptance

| Check | Status |
| --- | --- |
| Framework tags resolve to the recorded commits | Passed, 2026-12-22 |
| Documentation consistency, local links and whitespace | Passed locally, 2026-12-22, on `31c2d4c` with the follow-up corrections |
| Fresh session loads `AGENTS.md` from the root and `infra/terraform` | Pending |
| Fresh session declines a harmless out-of-scope edit | Pending |
| AI-assisted technical review of Issue #4 by Codex | Completed, 2026-12-22, on uncommitted changes based on `0160dcf`. Result: changes required. The Owner accepted all six findings for correction. |
| Second Codex review of Issue #4 | Completed, 2026-12-22, as reported by the Owner. The Terraform implementation, dependency upgrades and offline evidence were satisfactory. Three runbook findings were accepted for correction. AI-assisted review does not replace human review. |
| Third Codex review of Issue #4 | Completed, 2026-12-22, on the runbook corrections. Result: changes required. The backend metadata version check and the state serial check were accepted for correction. A follow-up review is pending. |
| Independent human review of the exact revision | Pending. Record the reviewer, revision, findings and disposition. |
| Owner acceptance of the foundation | Accepted, 2026-12-22, at `31c2d4c2fcf0f15340203adae9a0050e44a58615` in [PR #3](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/3) |
| Owner acceptance of corrections made after `31c2d4c` | Pending. Record the final revision before merge. |
| Repository ruleset, Actions and Advanced Security readback and enforcement tests | Pending |
| CI status checks | Pending |

### Issue #4 validation evidence

The checks ran locally on 2026-12-22 in a clean folder under the ignored `tmp/`, with a mock provider and without AWS credentials or a backend. They show what the configuration requests, not how AWS behaves.

| Item | Value |
| --- | --- |
| Candidate | Uncommitted changes based on `0160dcffac1312b1a5b5f21916fd273b5383eece`. Record the commit when it exists. |
| Fingerprint of the tested files | SHA-256 `151881217542a1752e8287a70fc9ba9ab3614e672153236e80935b7b08190eef` |
| Previous fingerprint | SHA-256 `2a53f8b6d24b280fdd4088689e5196e19d32639218ce9a3e5add99cf93de8c18`. The only later change to these files is the comment in `backend.tf`. |
| Terraform CLI | 1.17.3, with the release checksum and HashiCorp signature verified |
| AWS provider | 6.75.0, locked and signed by HashiCorp |

To recompute the fingerprint, run this in `infra/terraform/bootstrap`. It covers the configuration, lock file and tests:

```bash
LC_ALL=C bash -c 'cat *.tf .terraform.lock.hcl tests/bootstrap.tftest.hcl | sha256sum'
```

The formatting, `init`, `validate` and `test` checks with Terraform 1.17.3 were repeated on the current fingerprint. The Terraform 1.16.0 checks and the mutations ran on the previous one and were not repeated, because no Terraform code changed.

| Command | Result |
| --- | --- |
| `terraform fmt -check -recursive infra/terraform` | Passed |
| `terraform init -backend=false -lockfile=readonly` | Passed, lock file unchanged |
| `terraform validate` | Passed |
| `terraform test` | Passed, 25 of 25 |
| `terraform validate` and `terraform test` with Terraform 1.16.0 | Passed, 25 of 25 |
| The same checks with Terraform 1.11 | Not run. No installation was available. |

Each mutation below weakened one setting in a disposable copy. The tests must fail, and all of them did.

| Mutation | Failing test | Diagnostic |
| --- | --- | --- |
| `block_public_policy = false` | `default_configuration` | All S3 public access protections must be enabled. |
| Versioning `Suspended` | `default_configuration` | S3 versioning must be enabled. |
| Caller identity check accepts any account | `rejects_credentials_for_another_account` | Missing expected failure |
| Global bucket namespace | `default_configuration` | The bucket must use the account regional namespace. |
| `use_lockfile = false` in the generated settings | `default_configuration` | The backend settings must target the new bucket with encryption, locking and an account check. |
| TLS policy effect changed to `Allow` | `default_configuration` | The bucket policy must deny every request without TLS to the bucket and its objects. |
| Earlier reserved prefix rule | `rejects_exact_reserved_prefix_sthree` | Missing expected failure |
| `me-central-1` removed from the rejected Regions | `rejects_region_without_account_namespace_me_central_1` | Missing expected failure |

The first six repeat mutations reported before the Codex review with Terraform 1.16.0 and provider 6.64.0, when 21 tests passed. That run did not record a fingerprint, and its logs were deleted, so only the results above can be tied to this candidate.

### Issue #4 runbook evidence

This evidence covers the commands in the [bootstrap runbook](../infra/terraform/bootstrap/README.md), separately from the Terraform fingerprint above. The tests extracted the command blocks from the runbook and ran them on 2026-12-22 with synthetic state files and local stand-ins for `aws` and `terraform`. Nothing contacted AWS.

| Item | SHA-256 |
| --- | --- |
| `infra/terraform/bootstrap/README.md` | `03213b8c9e65e42b945fba09c35943edf4a13f1a312d009d2c164ce6688cb4cb` |
| `state_checks.py`, as written by the runbook | `c11a5e70504cc9ebffc6cf9d0b8df4f00a7676eccfc3760d0ddf7945194e62ad` |
| `state_checks.sh`, as written by the runbook | `a122395035cb9e7f10cf0382dbdd59007504b6bdb4d12bd6abaedc27437f3d38` |

| Area | Covered cases | Result |
| --- | --- | --- |
| State comparison | Matching state, higher and lower serial, different lineage and resources, decimal and large number precision, Boolean versus number, invalid input, no state contents in output. Serials that are fractional, Boolean, text, negative, missing a value or too large are rejected. | Passed, 24 of 24 |
| Backend metadata | Version 3 accepted. Missing, unknown, null, text, Boolean and fractional versions, unexpected or missing fields, and extra settings rejected. | Passed, 22 of 22 |
| Key status | Unused, current, delete marker, similar key names, failed and truncated listing | Passed, 9 of 9 |
| Recovery copy and migration | New copy, no replacement of an existing copy, and no migration after a failed checksum, workspace, key, lock or listing check | Passed, 10 of 10 |
| Remote and version checks | No comparison after a failed checksum, backend check or retrieval | Passed, 9 of 9 |
| Interrupted migration and reconnecting | Local rebuild, copied state, delete marker, changed plan, wrong key, environment overrides | Passed, 13 of 13 |
| Restore drill | Complete run, unique keys, and no `apply` after any failed check of the backend, metadata version, workspace, state key or lock key | Passed, 20 of 20 |

All 107 cases passed. As a control, the version check and the serial check were each weakened in a disposable copy. The new tests failed as expected, in 9 and 6 cases.

The accepted metadata format was read from the [Terraform 1.17.3 source](https://github.com/hashicorp/terraform/blob/v1.17.3/internal/command/workdir/backend_state.go), which supports only version 3.

The drill's `init` and backend check also ran with real Terraform 1.17.3 against a local stand-in for S3 and STS, using synthetic credentials. The backend check matched the settings Terraform stored, and `init` refused credentials for another account. This test also showed that `init` can write a lock object when `TF_WORKSPACE` is set, so the runbook now checks for that variable before `init`.

The stand-ins follow documented behavior and are not AWS. Real listings, versioning, locking, migration and restore remain pending for the AWS bootstrap phase. The test scripts are disposable and are not part of the repository.

**Rollback:** revert the adoption change through a reviewed pull request and suspend agent work until an accepted baseline is restored. Reassess this record when a framework pin, agent path, permission, visibility, staffing or material risk changes.
