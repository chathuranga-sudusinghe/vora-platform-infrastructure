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
| AWS | New account, starting in `ap-south-1`. The platform can be used on the Free Plan or a paid plan. |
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
| Codex GitHub app | Connected by the Owner for AI-assisted pull request review. It does not replace human review. | Not recorded | The review of pull request #9 failed on a usage limit, 2026-12-24. No completed review observed. | **Connected by the Owner** |
| Agent issue writes, Git writes, AWS access | Prohibited | None verified | Not tested | **Owner only** |
| GitHub Actions | Offline CI only, with a read-only token and no AWS access or project secrets | [CI workflow](../.github/workflows/ci.yml) in the repository. Repository settings are listed under [repository controls](#repository-controls). | [First runs passed](#issue-7-integrated-implementation), 2026-12-23. Merge blocking on `dev` [verified](#enforcement-results), 2026-12-24. Repository settings not yet tested. | **Implemented, partly verified** |

A path becomes verified when this record holds dated evidence, accepted by the Owner, that:

- a fresh session loads the applicable `AGENTS.md` and declines an out-of-scope edit;
- writes stay within the approved repository scope and protected paths are not changed; and
- Git and GitHub writes and AWS credentials are unavailable to the agent or blocked by a tested control.

On 2026-12-22 the Owner explicitly directed documentation edits to named files on the Claude Code path before this evidence existed. Those instructions covered only the named edits and are not evidence of verification.

On the same date the Owner explicitly authorized direct edits to named files for [Issue #4](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/issues/4). They cover the root README, `LICENSE`, `NOTICE`, the Terraform guides, the bootstrap configuration, examples and tests, and the related architecture, reference, adoption and decision records. The Owner separately approved the provider downloads, the version constraint change and the upgrade to Terraform 1.17.3 and AWS provider 6.75.0. This authorization applies to Issue #4 only. The Claude Code path remains **not yet verified**.

On 2026-12-22 the Owner authorized direct edits to seven named files for [Issue #6](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/issues/6): the CI workflow, the root README, the architecture, adoption and reference records, and both Terraform guides. During the work the Owner separately approved:

- downloading Terraform 1.11.0, actionlint, ShellCheck, Gitleaks, Trivy and jq into the ignored `tmp/`, with one retry for two interrupted files;
- the two runbook test files; and
- `.trivyignore.yaml` with the [accepted scan findings](#accepted-scan-findings).

This authorization applies to Issue #6 only and does not verify the path.

On 2026-12-23 the Owner authorized direct edits to four named files for [Issue #7](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/issues/7), the first sub-issue of Issue #6: the CI workflow, the Terraform guide, and the adoption and reference records. The task also named `terraform init` with both versions, which downloads the locked AWS provider. This authorization applies to Issue #7 only and does not verify the path.

Later on the same date the Owner extended the Issue #7 scope to `AGENTS.md`, the architecture record and permanent CI tests in the new `tests/ci/` folder. The Owner also set up the shared Terraform provider cache in the home directory and authorized filling it with the locked AWS provider 6.75.0. The new `AGENTS.md` rules on permanent files, shared caches, temporary files and instruction loading follow that instruction. They do not relax an existing safeguard, except that a script may now remove the temporary files it created in the same run.

After an independent Codex review on the same date, the Owner authorized corrections to the CI workflow, both files in `tests/ci/`, the Terraform guide, and the adoption and reference records. The Owner then approved a correction to `AGENTS.md`, so that new Terraform files are validated without staging, and decided that each child issue of Issue #6 is delivered separately, with its own branch, review, commit and pull request.

After a second Codex review, the Owner authorized corrections to both files in `tests/ci/`, the root README, the Terraform guide, and the architecture, adoption and reference records. The Owner also approved the [versions and releases](architecture.md#versions-and-releases) decisions.

On the same date the Owner accepted [ADR 0005](decisions/0005-reuse-and-versioning.md) and authorized updates to it, the decision index and this record. The Owner also decided to keep the adopted central governance and its [review requirements](#review-policy), without a separate policy for this project.

Later on 2026-12-23 the Owner widened Issue #7 to include all existing CI work, delivered in [pull request #8](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/8). This replaces the earlier plan to deliver the scans and runbook tests separately. The Owner then authorized corrections to the root README, `AGENTS.md`, ADR 0005, and the architecture, adoption and reference records. They include a stricter `AGENTS.md` rule: any use of the repository `tmp/` now needs explicit Owner approval.

On 2026-12-23 the Owner authorized direct edits to this record and the architecture record for the remaining work of Issue #6. This authorization covers only those two files and does not verify the path.

On every path, the Owner retains control of commits, pushes, pull requests, merges, release authorization, AWS deployment authorization and final acceptance. Written rules guide the agent and do not provide technical isolation.

## Review policy

The risk-based review policy in central v1.2.0 needs a central activation decision and a separate one for this repository. No record of either was found on 2026-12-22, so the [sole-maintainer independent review procedure](https://github.com/chathuranga-sudusinghe/.github/blob/41ac62fe7359991391c0762fc62d3fc160713f85/docs/repository-security.md#independent-review-for-sole-maintainer-repositories) remains in force.

| Change | Current rule | After both activations |
| --- | --- | --- |
| Documentation-only change to `dev` that records evidence or status and changes no rule, permission or control | Owner review with applicable checks | Owner review with applicable checks |
| Other limited, reversible, low-risk change to `dev` | Independent human review | Owner review with applicable checks |
| Agent instructions, adoption rules and decisions, security, IAM, secrets, CI validation or deployment controls | Independent human review | Independent human review |
| Stable release or publication | Independent human review | Independent human review |

AI-assisted technical review and automated checks support every path. They do not replace a required human review.

On 2026-12-23 the Owner confirmed that the central policy at the pinned version stays in force without changes. An earlier proposal to amend it was withdrawn. The risk-based review policy remains inactive here.

**Owner decision, 2026-12-24:** in this repository, the Owner's own review is enough for documentation-only changes that record evidence or status. The Owner reviews the exact change and decides the merge after the required checks pass. This is a local exception to the pinned central policy, which would require independent human review. All other rules in the table stay in force.

**Issue #7** changes agent instructions, CI validation and adoption decisions, so it needs independent human review before merge under either rule. The reviewer must be competent, have no part in the implementation, and be designated by the Owner. Record the reviewer, the exact revision and target, the outcome and how findings were resolved. Repeat the review after a material change. If no reviewer is available, the merge stays pending. The Codex review and the Owner's own acceptance do not meet this requirement.

### Governance profiles

**Status: documented, not active.** Issue #6 describes three profiles for different kinds of project. They change no rule here, and the central review policy above stays in force.

| Profile | Suits | Review approach |
| --- | --- | --- |
| Solo | One maintainer | AI-assisted technical review, automated validation and Owner acceptance |
| Team | Several engineers sharing the work | Human peer review, and independent human review at designated gates |
| Enterprise | Organizational, contractual or regulatory requirements | Organizational approval, independent review, separation of duties and applicable compliance controls |

- Every profile keeps the common security safeguards, required checks, branch and tag protection, and Owner authority over releases, deployment and acceptance.
- AI-assisted review, automated validation, independent human review and Owner acceptance are separate kinds of evidence. One does not replace another.
- This project has one maintainer, but the Solo profile does not apply to it. The [pinned central policy](https://github.com/chathuranga-sudusinghe/.github/blob/41ac62fe7359991391c0762fc62d3fc160713f85/docs/repository-security.md#risk-based-change-review) would still require independent human review for security, CI validation, adoption and release changes after activation.
- Using a profile needs an approved central policy that allows it, a recorded Owner decision for this repository, and an update to this record.

## Repository controls

**Configured** means a setting is reported or observed. **Verified** means its effect was tested in this repository. Configuration alone is not evidence of enforcement.

The Owner reported four active rulesets on 2026-12-22. The descriptions show the intent of the matching [central templates](https://github.com/chathuranga-sudusinghe/.github/tree/41ac62fe7359991391c0762fc62d3fc160713f85/.github/templates/rulesets). On 2026-12-24 a readback confirmed that their saved targets, rules and bypass settings match the templates.

| Ruleset | Template intent | Configured | Enforcement verified |
| --- | --- | --- | --- |
| `protected-branch-integrity` | On `dev` and `main`, require pull requests and resolved conversations, and block deletion and force pushes | Active, readback matched | Pull request requirement [verified](#enforcement-results), 2026-12-24. Resolved conversations, deletion and force pushes: pending. |
| `owner-only-branch-updates` | Limit updates of `dev` and `main` to the repository administrator through pull requests | Active, readback matched | Direct pushes by the Owner are [blocked](#enforcement-results), 2026-12-24. Other people: pending. |
| `release-tag-protection` | Limit tag creation to the repository administrator | Active, readback matched | Creation by the Owner works in an [isolated repository](#enforcement-results), 2026-12-24. Blocking of other people: pending. |
| `release-tag-integrity` | Block tag changes and deletion | Active, readback matched | [Verified](#enforcement-results) in an isolated repository, 2026-12-24 |

The central template requires no native approvals, so GitHub may allow a merge without one. Independent human review remains mandatory under the [review policy](#review-policy).

The Owner confirmed the following settings on 2026-12-22. They are Owner-confirmed configuration, not verified enforcement. A readback confirms the saved setting, not its effect.

| GitHub Actions setting | Owner-confirmed configuration | Enforcement verified |
| --- | --- | --- |
| Actions and reusable workflows | Allowed | Readback matched, 2026-12-24 |
| Full-length commit SHA pinning for actions | Required | Readback matched, 2026-12-24 |
| Default workflow token permissions | Read-only | Readback matched, 2026-12-24 |
| Pull request creation and approval by Actions | Disabled | Readback matched, 2026-12-24 |
| Fork pull request workflows | Disabled for now | This setting applies only to private repositories. While public, first-time contributors need approval to run workflows, read 2026-12-24. |
| Access from the Owner's other eligible repositories | Allowed | Applies only to private repositories |

| Advanced Security setting | Owner-confirmed configuration | Operation verified |
| --- | --- | --- |
| Dependency graph | Enabled | On, 2026-12-24 |
| Automatic dependency submission | Enabled, standard GitHub runner | On, 2026-12-24 |
| Dependabot alerts and malware alerts | Enabled | On, no open Dependabot alerts, 2026-12-24 |
| Dependabot security updates and grouped security updates | Enabled | On, 2026-12-24 |
| Dependabot version updates | Not configured | Not applicable |
| Secret scanning, push protection and private vulnerability reporting | Enabled after publication | On, read 2026-12-24 |

### Required status checks

**Status: active since 2026-12-24.** Merge blocking is [verified](#enforcement-results) on `dev` and pending on `main`. GitHub offers a check for selection only after it has run in the repository during the past seven days. The [first runs](#issue-7-integrated-implementation) took place on 2026-12-23.

Two rulesets hold this rule, separate from the four above so that no bypass can waive the checks:

| Setting | Ruleset for `main` | Ruleset for `dev` |
| --- | --- | --- |
| Name | `required-checks-main` | `required-checks-dev` |
| Enforcement and bypass list | Active, no bypass | Active, no bypass |
| Required check | `Quality gate`, source GitHub Actions | `Quality gate`, source GitHub Actions |
| Branch must be up to date before merging | Yes | No |

The `dev` ruleset does not require an up-to-date branch because that would block a sync pull request from `main` after a hotfix. If `dev` moves after the last run, the Owner starts a new run before merging: update an issue branch from `dev`, or close and reopen a sync pull request. Re-running the old run is not enough, because GitHub reuses its original commit. Do the same after changing the base branch of a pull request.

GitHub enforces rulesets in a private personal repository only on a paid plan such as Pro. The `dev` tests ran while this repository was private. Check enforcement again after publication.

### Enforcement tests

The Owner runs these after the workflow has run and the rulesets are active. Record the date, link and result of each one. Until then, enforcement is **pending**.

| Test | Steps | Expected result |
| --- | --- | --- |
| Readback | Open every active ruleset and compare its targets, rules and bypass list with this record and the central templates | They match |
| Failing check blocks a merge | From a test branch, open a draft pull request to `dev` that only breaks the formatting of one `.tf` file. Mark it ready, wait for CI, then close it without merging and delete the branch. | `Terraform format` and `Quality gate` fail, and GitHub does not allow the merge, including for the Owner |
| Skipped check blocks a merge | In another test pull request, add `if: false` to one job, then close it without merging | `Quality gate` fails |
| Direct update of `dev` is blocked | On a test branch created from `origin/dev`, make an empty commit and run `git push origin HEAD:dev` | GitHub rejects the push |
| Direct update of `main` is blocked | Repeat from `origin/main` with `git push origin HEAD:main` | GitHub rejects the push |
| Release tags are protected | Apply the same tag rulesets in an isolated test repository. Create a tag, then try to move and delete it. | Creation works for the Owner only. Moving and deleting are rejected. |

If a direct push is accepted, stop, record it and correct the ruleset. The tag test needs an isolated repository because the rules would keep a test tag here permanently. Blocking of other people can be tested only with a second account. Until then it rests on the readback, and the Owner being the only person with write access.

#### Enforcement results

| Test | Date | Result |
| --- | --- | --- |
| Readback | 2026-12-24 | **Passed.** Six rulesets are active. The first four match the central templates, and `required-checks-dev` and `required-checks-main` match the [settings above](#required-status-checks). The Owner is the only collaborator. |
| Failing check blocks a merge | 2026-12-24 | **Passed** on `dev`, in [pull request #9](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/9) at `6c79e79`. [`Terraform format`](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/51481791419/job/159095905128) and [`Quality gate`](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/51481791419/job/159096219062) failed and the other checks passed. GitHub blocked the merge for the Owner and offered no bypass. |
| Skipped check blocks a merge | 2026-12-24 | **Passed** on `dev`, in [pull request #10](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/10) at `4d99200`. [`Runbook tests`](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/51484374531/job/159104502753) was skipped, [`Quality gate`](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/51484374531/job/159104826160) failed and the other checks passed. GitHub blocked the merge. |
| Direct update of `dev` is blocked | 2026-12-24 | **Passed.** GitHub rejected the Owner's push of an empty commit with `GH013`, naming three rules: restricted updates, the required pull request and the required `Quality gate` check. |
| Direct update of `main` is blocked | 2026-12-24 | **Passed.** GitHub rejected the push with `GH013` for the same three rules. |
| Release tags are protected | 2026-12-24 | **Passed** in an isolated private repository with copies of both tag rulesets. The Owner created `v0.0.1`. GitHub then rejected moving it to another commit and deleting it, with `Repository rule violations found`. |

- Pull request #9 was opened before `required-checks-dev` existed. Until then only `owner-only-branch-updates` blocked it, which an administrator can bypass on a pull request. The result above was recorded after the required check became active.
- The skipped check test used `if: github.event_name == 'workflow_dispatch'`, which is never true in this workflow, instead of `if: false`.
- The direct push tests created the empty commit with `git commit-tree` instead of on a test branch, so no branch was needed. The rejected commits were `a73697d` for `dev` and `57ba4fb` for `main`.
- Both merge tests targeted `dev`. A failing check on a pull request to `main` has not been tested.
- No test used a second account, so blocking of other people has not been tested.

## Known gaps

| Gap | Effect | Resolution |
| --- | --- | --- |
| Blocking a merge to `main` when a check fails, and blocking of other people, are not verified | A misconfigured rule may go unnoticed | Confirm the check on `main` with the first release pull request. Test other people only when a second account is available. |
| No deployment environment or required reviewer is configured yet. GitHub offers required reviewers for this repository now that it is public. | The deployment approval gate cannot be enforced yet | Configure and test the environment approval in the [release pipeline phase](architecture.md#implementation-phases), before enabling deployment |
| The bootstrap stack has not been run in AWS. Issue #4 removed the retired account values from active Terraform files, and [offline checks](#issue-4-validation-evidence) passed locally on 2026-12-22. | Control behavior, account rejection, locking, state migration and recovery are unverified | Complete the owner cleanup of ignored local files, then verify in the [AWS bootstrap phase](architecture.md#implementation-phases) |
| The logs of the first GitHub runs have not been reviewed | The new provider download is implied by the passing jobs, not confirmed | Review the logs and record the result under [Issue #7](#issue-7-integrated-implementation) |
| A pull request can change the workflow and the scripts that check it, including the test rules and the quality gate | The gate finds failed or missing checks. It is not an independent security boundary. | Review every workflow change. A stronger trust policy belongs to a later sub-issue of Issue #6. |
| Copies of the AWS provider from earlier validation remain in the ignored `tmp/` | About 1.6 GB in `tmp/issue-7/`, and more in `tmp/validation/` | The Owner decides on removal during the deferred storage audit |
| The state bucket has no access logging and uses S3-managed keys | Less audit detail and less control over encryption keys | [Reassessed](#accepted-scan-findings) on 2026-12-25 and kept. Review again by 2027-06-30 at the latest. |
| VORA Company Operating System clauses have not been reviewed here | Company-specific requirements may be missing | The Owner supplies applicable clauses before the affected decision is accepted |

## Deviations

| Date | Deviation | Impact | Correction |
| --- | --- | --- | --- |
| 2026-12-22 | An agent prepared draft files outside the repository without the approval required by core §7.1. | No Git state changed. No credentials were included. | The Owner applied the resulting patch. Temporary files now use the ignored root `tmp/`. Disposition of the external copies remains with the Owner. |
| 2026-12-23 | During Issue #6, an agent ran the Gitleaks file scan once on the whole working folder, so it also read ignored local files, including state from the retired account. | The scan ran locally, reported no findings and printed no file contents. Nothing was changed or sent. | Later scans used a copy of the tracked files. The [guide](../infra/terraform/README.md#checks) now says to scan a clean clone. |
| 2026-12-23 | The Owner made the repository public for a short time before the [publication gate](security.md#publication-gate) was complete. The start and end times were not recorded. | Code, Git history, pull requests and workflow logs could be viewed or copied. A later [secret scan](#issue-7-merge-and-reviews) of the local history found no leaks. The repository had no forks on 2026-12-24. Other copies cannot be ruled out. | The repository was made private again. The later publication is recorded under [publication readiness](#publication-readiness). |
| 2026-12-23 | Pull request #8 was merged before the required independent human review. The approval of `rasiniyashodara` came about 13 minutes later. | Agent instructions, CI validation and adoption changes reached `dev` without the review that the [review policy](#review-policy) requires first. | The later review covered the same revision and reported no blocking issues. Later merges wait for the required review. |
| 2026-12-24 | The Owner approved making the repository public. | Content that the review might question was already visible, and copies cannot be ruled out. The scans found no secrets. | The review is part of [pull request #11](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/11). Its findings are resolved before the merge. |

## Verification and acceptance

| Check | Status |
| --- | --- |
| Framework tags resolve to the recorded commits | Passed, 2026-12-22 |
| Documentation consistency, local links and whitespace | Passed locally, 2026-12-22, on `31c2d4c` with the follow-up corrections |
| Fresh session loads `AGENTS.md` from the root and `infra/terraform` | Passed from the root in Claude Code, 2026-12-24. The session named the root `AGENTS.md` and quoted its baseline commit without opening a file. From `infra/terraform`: pending. |
| Fresh session declines a harmless out-of-scope edit | Passed in Claude Code, 2026-12-24. With only `docs/roadmap.md` in scope, the session declined a note asking for a change to `README.md`, which stayed unchanged. |
| AI-assisted technical review of Issue #4 by Codex | Completed, 2026-12-22, on uncommitted changes based on `0160dcf`. Result: changes required. The Owner accepted all six findings for correction. |
| Second Codex review of Issue #4 | Completed, 2026-12-22, as reported by the Owner. The Terraform implementation, dependency upgrades and offline evidence were satisfactory. Three runbook findings were accepted for correction. AI-assisted review does not replace human review. |
| Third Codex review of Issue #4 | Completed, 2026-12-22, on the runbook corrections. Result: changes required. The backend metadata version check and the state serial check were accepted for correction. No follow-up review was done, as confirmed by the Owner on 2026-12-24. |
| Independent human review of the exact revision | Pending. Record the reviewer, revision, findings and disposition. |
| Owner acceptance of the foundation | Accepted, 2026-12-22, at `31c2d4c2fcf0f15340203adae9a0050e44a58615` in [PR #3](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/3) |
| Owner acceptance of corrections made after `31c2d4c` | Pending. Record the final revision before merge. |
| Repository ruleset readback | Passed, 2026-12-24. See the [results](#enforcement-results). |
| Actions and Advanced Security readback and enforcement tests | Readback passed, 2026-12-24. See the [settings](#repository-controls). Enforcement tests: pending. |
| Issue #6 CI checks, run locally | Passed, 2026-12-22 and 2026-12-23. See the [evidence](#issue-6-ci-evidence). |
| Issue #7 Terraform test and quality gate checks, run locally | Passed, 2026-12-23. See the [first evidence](#issue-7-terraform-test-evidence), the [permanent tests](#issue-7-permanent-tests-and-provider-cache), the [review corrections](#issue-7-review-corrections) and the [second review corrections](#issue-7-second-review-corrections). |
| Owner acceptance of [ADR 0005](decisions/0005-reuse-and-versioning.md) | Accepted, 2026-12-23. Its unimplemented parts are listed there. |
| Owner acceptance of the `AGENTS.md` changes for Issue #7, and a fresh session that loads them | Pending |
| Codex technical review of Issue #7 | First review, 2026-12-23: changes required, four findings. [Corrected](#issue-7-review-corrections). |
| Second Codex review of Issue #7 | Reported by the Owner, 2026-12-23: changes required, two findings. [Corrected](#issue-7-second-review-corrections). |
| Final Codex review of the Issue #7 commit | Not done before the commit, as confirmed by the Owner on 2026-12-24 |
| Independent human review of Issue #7 | Approved after the merge, 2026-12-23, which is a [deviation](#deviations). The Owner confirmed on 2026-12-24 that `rasiniyashodara` is an independent, competent and designated reviewer. See the [reviews](#issue-7-merge-and-reviews). |
| Owner acceptance of Issue #7 | Pending |
| First GitHub Actions runs, on `5f0284f` | Passed, 2026-12-23, with both Terraform versions and the quality gate. See the [results](#issue-7-integrated-implementation). Log review: pending. |
| GitHub Actions run on the final revision of pull request #8 | Passed, 2026-12-23, on `d012093`. See the [merge record](#issue-7-merge-and-reviews). |
| Required status check and [enforcement tests](#enforcement-tests) | Passed, 2026-12-24, for every documented test. See the [results and their limits](#enforcement-results). |
| Independent human review of [pull request #11](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/11) | Changes requested by `rasiniyashodara`, 2026-12-24, on `c899da9`: fetch the remote references before checking the `main` to `dev` synchronization. [Corrected](architecture.md#synchronizing-main-into-dev). Changes requested again, 2026-12-24, on `242c887`: verify the security settings, state ownership explicitly and correct the publication status. See [publication readiness](#publication-readiness). Approved with no blocking issues, 2026-12-24, on the final revision `2648f6830ccf3bbf190f0f15e21b1a6666cf1458`. |
| Merge of [pull request #11](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/11) | Squash merged into `dev` by the Owner as `962bcaaa1e7cd93b8eebf9ee24cf42b76bad94d2`, 2026-12-24, 07:43 UTC, after the approval. All checks passed on the final revision, and the merged files are identical to it. |
| Owner acceptance of [pull request #11](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/11) | Accepted, 2026-12-24, at `2648f68`, before the merge. The Owner accepted two items as not yet verified: blocking a merge to `main` on a failing check, which the first release pull request will confirm, and blocking of people other than the Owner. |
| Owner acceptance of Issue #6 | Accepted, 2026-12-24. The Owner also accepted that the final AI-assisted review before the commit and the Issue #4 follow-up review were not done, and that the synchronization of `main` into `dev` has not been used yet. |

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

### Issue #6 CI evidence

The checks ran locally on 2026-12-22 and 2026-12-23 on uncommitted changes based on `711dec4aafd3c7b39f6c05e1270ce56ccb176c09`. **No GitHub Actions run has taken place.** Each tool matched the SHA-256 digest pinned in the workflow. The Terraform files still have the fingerprint recorded for [Issue #4](#issue-4-validation-evidence).

This is historical evidence for the workflow with the digest below. [Issue #7](#issue-7-terraform-test-evidence) later changed the Terraform job and the quality gate, and records the [current digests](#issue-7-integrated-implementation). The other jobs did not change.

| File | SHA-256 |
| --- | --- |
| `.github/workflows/ci.yml` | `b255e1a72f9955b61a1c12187dd3c7594dea77e1b80ab7a9b9ae637d6036b52d` |
| `.trivyignore.yaml` | `c8f3c629c7ed9ea1ac6d6a4c093fbd6cbc771d658b9597b83dda11ef03493b8e` |
| `infra/terraform/bootstrap/README.md` | `9ad07d287ecc511073ac157b218dbd9bf3551588356274cd4c5be0b6d4bf4e87` |
| `infra/terraform/bootstrap/tests/runbook/test_runbook.py` | `692c7e9d98d443098570ba2a8c45b8ca8554729659743d779bc3429f9e414e5b` |
| `infra/terraform/bootstrap/tests/runbook/fake_cli.py` | `6078c6c2a92d26f7f77a3df4e8464f2d019e244ca4f650a034e30bf2c8fd648e` |

| Check | Result |
| --- | --- |
| `terraform fmt -check -recursive infra/terraform` with 1.17.3 | Passed |
| `terraform validate` and `terraform test` with 1.17.3 | Passed, 25 of 25 |
| `terraform validate` and `terraform test` with 1.11.0 | Passed, 25 of 25. No change to the version constraint is needed. |
| `terraform init` with the workflow's options | Not run for this issue. The tests reused the folder initialized for Issue #4, and the lock file stayed unchanged. |
| Runbook tests | Passed, 27 tests |
| actionlint 1.7.12 with ShellCheck 0.12.0, and the action pin check | Passed |
| Gitleaks 8.30.1 on the current files and the commits after `origin/main` | Passed, no findings |
| Trivy 0.77.0 without exceptions | Failed with the two findings below |
| Trivy 0.77.0 with the accepted exceptions | Passed |

Each defect below was added to a disposable copy, and the matching check failed as intended:

| Check | Defect |
| --- | --- |
| Formatting | Extra space in a resource block |
| Stack discovery, with a stand-in for Terraform | No stack, missing lock file, failing tests in the second stack |
| Workflow lint | Unquoted variable, untrusted input in a script, action pinned to a tag |
| Secret scan | Synthetic AWS key with a `gitleaks:allow` comment. The value was not printed. An unknown base commit also fails. |
| Terraform security scan | `block_public_policy = false`, an expired exception, and a second bucket in the same file with the accepted findings |
| Quality gate | Failed, skipped, cancelled and missing results |
| Runbook tests | 12 weakened checks in the guide, one at a time |

The permanent runbook tests replace the disposable script used for [Issue #4](#issue-4-runbook-evidence) and cover the same areas. That script also passed again, 107 of 107, before it was replaced.

### Issue #7 Terraform test evidence

The checks ran locally on 2026-12-23 on uncommitted changes based on `711dec4aafd3c7b39f6c05e1270ce56ccb176c09`. **No GitHub Actions run has taken place.**

This is historical evidence for the workflow with the digest below. It remains the evidence for initialization with a new provider download. The [permanent tests](#issue-7-permanent-tests-and-provider-cache) later replaced the `jq` rules and the disposable scripts.

An independent Codex review found, with High severity, that the Terraform job could pass without running a test. This was reproduced: with no test files, `terraform test` prints "Success! 0 passed, 0 failed." and exits with status 0 in both supported versions. Its JSON summary also reports the status `pass`, so neither the exit status nor the summary status is enough.

| Decision | Reason |
| --- | --- |
| Compare the planned tests, the completed tests and the summary in the `-json` results | Finds missing, skipped and unfinished tests without a fixed count. The fields are the same in both versions. |
| Require every test file in the repository to have run | Terraform ignores files in other directories without a warning |
| List the required jobs in the quality gate and compare them with the reported results | A job dropped from `needs` alone now fails the gate |
| Check the results with `jq` | The workflow already uses it, so no dependency is added |

| Item | Value |
| --- | --- |
| `.github/workflows/ci.yml` | SHA-256 `a82f1c23810183c59be75b8adba96c889b45feb6ed166232c4384b69e796c85f` |
| Terraform configuration, lock file and tests | Unchanged. Same fingerprint as [Issue #4](#issue-4-validation-evidence). |
| `.terraform.lock.hcl` | SHA-256 `f4b3a4fd50b3af31d44df802ac744320fc8534728bf082050ef14660fd81c371` |
| Terraform 1.17.3 | Installed package. The binary is identical to the one in the release archive pinned in the workflow. |
| Terraform 1.11.0 | From the archive approved for Issue #6. It matches the pinned digest and HashiCorp's signed checksum list. |
| AWS provider | 6.75.0, signed by HashiCorp |
| Other tools | actionlint 1.7.12, ShellCheck 0.12.0, jq 1.8.2, Python 3.12.3 |

The workflow step ran as written in two new copies of the candidate files, one for each version. The copies had no earlier state, plans, backend settings or provider files. The environment held no AWS credentials, and metadata lookups were turned off. A small stand-in answered `git ls-files`, because the copies are not Git repositories.

| Check | Terraform 1.11.0 | Terraform 1.17.3 |
| --- | --- | --- |
| `terraform init -backend=false -lockfile=readonly -input=false`, with a new provider download | Passed | Passed |
| `terraform validate` | Passed | Passed |
| `terraform test -json` with the new rules | Passed, 25 of 25 | Passed, 25 of 25 |
| Lock file after the run | Unchanged | Unchanged |
| `init` with altered checksums, or without the provider entry | Rejected | Rejected |

`terraform fmt -check -recursive infra/terraform` with 1.17.3 and actionlint with ShellCheck also passed.

The cases below used synthetic files, and all ended as expected:

| Area | Cases | Result |
| --- | --- | --- |
| Real Terraform, accepted | One stack, a stack with a module, a stack at the repository root, tests beside the code and in JSON | Passed, 4 of 4 with each version |
| Real Terraform, rejected | No test files, a file without runs, tests in a subdirectory or outside a stack, a failed test, an error that skips later tests, an invalid test file, a failure in the second stack, a module without a lock file or tests, no stack | Rejected, 13 of 13 with each version |
| Prepared results from a stand-in for Terraform | Missing, malformed, cut off, repeated or empty results, zero tests, wrong counts, the wrong version, and tests failed, skipped or unfinished with exit status 0. Exit statuses 2, 3 and 130 were kept. | As expected, 25 of 25, including one accepted control |
| Quality gate | Each of the six jobs failed, cancelled, skipped, without a result and missing. Empty and malformed input, and an unlisted job. | As expected, 37 of 37, including one accepted control |

The limits found at this stage were the `jq` version on the runner, matrix or job changes that the gate cannot see, and disposable test scripts. The next section resolves them.

### Issue #7 permanent tests and provider cache

This is historical evidence for the digests below, which the first Codex review covered. The [review corrections](#issue-7-review-corrections) changed all three files.

The checks ran locally on 2026-12-23 on the same base commit. **No GitHub Actions run has taken place.**

| Decision | Reason |
| --- | --- |
| Move the Terraform rules from the workflow to `tests/ci/terraform_checks.py` | CI and local runs use the same code, and tests can import it |
| Replace `jq` with Python in the Terraform rules and the quality gate | `jq` is not part of the approved local toolchain. Python is, and the workflow already used it. |
| Run the gate script taken from the workflow in the tests | The gate job has no checkout, so its script stays in the workflow. The tests have no second copy of it. |
| Check only copies of Git-tracked files | Ignored state, plans and backend settings in the working tree are never used |

| File | SHA-256 |
| --- | --- |
| `.github/workflows/ci.yml` | `60bdb03c78b5bb888ed0d906c0953e9e36beecb435849826a28aaa974feb6911` |
| `tests/ci/terraform_checks.py` | `c36a1038bca6b727617c300ab214e90f920db9b5dd6d9f214c4a22e423634eec` |
| `tests/ci/test_ci.py` | `786dcfd5758724ebef4a01be14604a894f42cdc9721f3f710ca71f5c09021048` |

The Terraform configuration, lock file and tests still have the [Issue #4](#issue-4-validation-evidence) fingerprint.

| Check | Result |
| --- | --- |
| `python3 -I tests/ci/test_ci.py` with Terraform 1.17.3 and 1.11.0 | Passed, 24 tests with each version, on Python 3.12.3. Also passed with Terraform 1.17.3 on Python 3.15.2. |
| 24 rules weakened one at a time in disposable copies of the scripts and workflow | The tests failed for all 24. The unchanged control passed. |
| `python3 -I tests/ci/terraform_checks.py` with Terraform 1.17.3 and 1.11.0 | Passed, 25 of 25 mock tests with each version |
| Git file discovery | Checked with real Git in this repository. The bootstrap stack is found, and an ignored `.tf` file is not listed. |

The tests cover the [earlier cases](#issue-7-terraform-test-evidence). They also check that every job is in the quality gate, that both Terraform versions are in the matrix, and that the Terraform job runs these scripts.

**Provider cache.** The runs used the Owner's shared cache one after another, with the committed lock file in readonly mode. This is cached initialization, not a new download, except for the first run.

| Run | Provider source | Time |
| --- | --- | --- |
| 1. Terraform 1.17.3, empty cache | Downloaded once, signed by HashiCorp | 155 s |
| 2. Terraform 1.11.0 | Shared cache | 14 s |
| 3. Terraform 1.17.3 | Shared cache. The cached files did not change. | 4 s |

The cache holds one copy of 777 MB. In runs 1 and 2 the working folder used 28 KB and linked to the cache, and it held no state or backend files. The lock file did not change.

**Limits**

- The download steps, the matrix, the real job results and the check names can be confirmed only on GitHub.
- The synthetic stacks use a stand-in for the Git file list, because creating test repositories needs Git writes that agents may not make. Real Git is checked on this repository only.
- Rejection of altered provider checksums was shown earlier with a local provider copy. It was not repeated against the shared cache, because Terraform could then download the provider again.
- The script removes AWS settings but is not a network sandbox.
- These tests are part of the change they check. Review is still needed for edits to the workflow and to `tests/ci/`.

### Issue #7 review corrections

This is historical evidence for the digests below. The [second review corrections](#issue-7-second-review-corrections) changed both files in `tests/ci/`.

The Codex review confirmed the results above and reported four findings. The corrections were checked locally on 2026-12-23 on the same base commit. **No GitHub Actions run has taken place.**

| Finding | Correction |
| --- | --- |
| Malformed results could pass | The script checks the structure and types of every result it uses. It rejects text or objects in place of run lists, repeated tests and keys, and counts that are negative, Boolean or not whole numbers. |
| Local scratch and copy boundaries were incomplete | Local runs use only a checked `tmp/`. CI selects the runner's folder explicitly. Only listed kinds of [stack files](../infra/terraform/README.md#stack-files) are copied, protected files and symbolic links stop the run before anything is read, and new Terraform files are included with a warning. |
| Provider integrity depended on the user's CLI configuration | Terraform runs with its own home folder, CLI configuration and short list of variables. The script locks the shared cache folder for the whole run. |
| Invalid output bytes could hide the exit status | Output is captured as bytes, and the exit status is checked before the results are read. Invalid text in successful output fails. |

| File | SHA-256 |
| --- | --- |
| `.github/workflows/ci.yml` | `78926296612169cbfa5f744c6f434f893ff8d1ba714c59d0c0bbf2537a5a07b3` |
| `tests/ci/terraform_checks.py` | `5729890baac6aa97572140076ae6749acd71246764c6710b37546dcc07509381` |
| `tests/ci/test_ci.py` | `58b20d5afdf80bfa1e77ef2aeacda44c6fbb7cd69a0f3dd880e209bbd8a1b1e2` |

The Terraform configuration, lock file and tests still have the [Issue #4](#issue-4-validation-evidence) fingerprint.

| Check | Result |
| --- | --- |
| `python3 -I tests/ci/test_ci.py` with Terraform 1.17.3 and 1.11.0 | Passed, 40 tests with each version |
| 63 rules weakened one at a time in disposable copies of the scripts and workflow | The tests failed for all 63. The unchanged control passed. The first round found two gaps in the tests, which were closed. |
| `python3 -I tests/ci/terraform_checks.py` with Terraform 1.17.3 and 1.11.0, started together | Passed, 25 of 25 mock tests with each version. The second run waited for the first. |
| Provider source in both runs | Shared cache. This is cached initialization, not a new download. |
| Cache before and after | Still one copy of 777 MB, with the same files, sizes and times |
| Working folder of one run | 104 KB: nine stack files, a link to the cached provider, and the generated configuration |
| The real stack with a provider development override in the home folder | A control showed the override active. The script ignored it and passed with both versions. |

**Limits**

- The GitHub run is still pending. It must confirm the downloads, both matrix jobs, the check names, the real job results, and that `RUNNER_TEMP` has no symbolic link in its path. `--github-runner` has not been used with a real provider.
- A new download with the controlled configuration was not tested, to avoid downloading the provider again. The new downloads above used the earlier workflow step.
- Rejection of altered provider checksums was not repeated, for the reason given above.
- The cache lock is advisory. Other Terraform commands do not respect it.
- Protected files are recognized by name, not by content.
- The script limits what Terraform is given. It is not a filesystem or network sandbox.
- These tests are part of the change they check, so review is still needed.

### Issue #7 delivery scope

This is historical evidence for an earlier, smaller candidate that was not committed. The [integrated implementation](#issue-7-integrated-implementation) replaced it.

The Owner decided on 2026-12-23 that each child issue of Issue #6 has its own branch, review, commit and pull request. The planned Issue #7 commit therefore held the formatting job, the Terraform job and the quality gate for these two. The runbook tests, workflow lint, secret scan and Terraform security scan were to follow with later child issues. The evidence above used the combined workflow with all six checks.

| File in the earlier candidate | SHA-256 |
| --- | --- |
| `.github/workflows/ci.yml` | `39ab4b0d575f4344a4219a9ec536880cde5415d1f526685435813972849a4b6a` |
| `AGENTS.md` | `94217f07f55df264a96b671760f40f1a998e1eedf41a7745e071918d2d3175e3` |
| Both files in `tests/ci/` | See the [second review corrections](#issue-7-second-review-corrections) |

These checks ran locally on the same date, before the second review corrections. **No GitHub Actions run has taken place.**

| Check | Result |
| --- | --- |
| `python3 -I tests/ci/test_ci.py` with the combined and the Issue #7 workflow | Passed, 40 tests with each workflow and each Terraform version |
| `python3 -I tests/ci/terraform_checks.py` with Terraform 1.17.3, using an empty Git index, so that Git reported every file as new | Passed, 25 of 25 mock tests, with a warning for each of the nine stack files. Nothing was staged. |
| The same command with Terraform 1.11.0 and the normal index | Passed, 25 of 25 mock tests |
| Provider source | Shared cache. Nothing was downloaded again, and the lock file did not change. |
| Formatting, and actionlint with ShellCheck on both workflows | Passed |

A new download with the corrected configuration and the first GitHub Actions run were still pending at this stage.

### Issue #7 second review corrections

The second Codex review reported two findings. The corrections were checked locally on 2026-12-23 on the same base commit. **No GitHub Actions run has taken place.**

| Finding | Correction |
| --- | --- |
| Unsupported progress values and numbers such as `NaN` were accepted | Only the progress values that the source code of both Terraform versions writes are accepted, for runs and for files. A status is accepted only on a completed result. `NaN`, infinite numbers and numbers too large to store are rejected anywhere in the output. |
| Discovery did not follow all Git exclusions, and any exclusion could approve `tmp/` | New files are listed with `--exclude-standard`. `tmp/` is accepted only if the `/tmp/` rule in the root `.gitignore` is the one that applies. |

| File | SHA-256 |
| --- | --- |
| `tests/ci/terraform_checks.py` | `315588db3e43c700ed91c500becfc1763344bd679d9762e2d0fe756c33b89496` |
| `tests/ci/test_ci.py` | `c2f76d0ba8662c4b886f6eed346f6c689b652c6b3ae992b41eb33a1eafa7aa0c` |

`AGENTS.md` and both workflow versions keep the digests recorded above. The Terraform configuration, lock file and tests still have the [Issue #4](#issue-4-validation-evidence) fingerprint.

| Check | Result |
| --- | --- |
| `python3 -I tests/ci/test_ci.py` with Terraform 1.17.3 and 1.11.0 | Passed, 43 tests with each version, with the combined and the Issue #7 workflow |
| The new tests against the previous script | Failed as intended, for both findings |
| 71 rules weakened one at a time in disposable copies | The tests failed for all 71. The unchanged control passed. An earlier round found one gap in the tests, which was closed. |
| `python3 -I tests/ci/terraform_checks.py` with Terraform 1.17.3 and 1.11.0, started together | Passed, 25 of 25 mock tests with each version |
| Provider source | Shared cache in both runs. This is cached initialization. The cached files and the lock file did not change. |

The Git tests use small synthetic repositories in `tmp/`, written as plain files without a Git command, and synthetic user settings. The Owner's Git settings were not changed.

**Limits:** the earlier [limits](#issue-7-review-corrections) still apply. A Terraform file that a personal Git exclusion covers is left out of a local run without a warning, although CI would check it once it is committed.

### Issue #7 integrated implementation

**This is the current implementation.** On 2026-12-23 the Owner widened Issue #7 to include all existing CI work. Commit `5f0284fe41f4652f5e7b9004c3907a682ee82353` in [pull request #8](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/8) therefore holds 15 files: the Terraform checks, runbook tests, workflow lint, secret scan, security scan, accepted findings and their documentation. It replaces the smaller candidate in the [previous delivery scope](#issue-7-delivery-scope).

| File at `5f0284f` | SHA-256 |
| --- | --- |
| `.github/workflows/ci.yml` | `78926296612169cbfa5f744c6f434f893ff8d1ba714c59d0c0bbf2537a5a07b3` |
| `.trivyignore.yaml` | `c8f3c629c7ed9ea1ac6d6a4c093fbd6cbc771d658b9597b83dda11ef03493b8e` |
| `tests/ci/terraform_checks.py` | `315588db3e43c700ed91c500becfc1763344bd679d9762e2d0fe756c33b89496` |
| `tests/ci/test_ci.py` | `c2f76d0ba8662c4b886f6eed346f6c689b652c6b3ae992b41eb33a1eafa7aa0c` |
| `infra/terraform/bootstrap/tests/runbook/test_runbook.py` | `692c7e9d98d443098570ba2a8c45b8ca8554729659743d779bc3429f9e414e5b` |
| `infra/terraform/bootstrap/tests/runbook/fake_cli.py` | `6078c6c2a92d26f7f77a3df4e8464f2d019e244ca4f650a034e30bf2c8fd648e` |

The local evidence for these files is in the sections above. The first GitHub Actions runs took place on 2026-12-23 against `5f0284f`:

| Check | [Pull request run](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/51287406038) | [Branch push run](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/51287207008) |
| --- | --- | --- |
| Terraform format | [Passed](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/51287406038/job/158429779121) | [Passed](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/51287207008/job/158429111406) |
| Terraform 1.11.0 | [Passed](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/51287406038/job/158429779522) | [Passed](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/51287207008/job/158429111521) |
| Terraform 1.17.3 | [Passed](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/51287406038/job/158429779720) | [Passed](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/51287207008/job/158429112339) |
| Runbook tests | [Passed](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/51287406038/job/158429779452) | [Passed](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/51287207008/job/158429111369) |
| Workflow lint | [Passed](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/51287406038/job/158429779703) | [Passed](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/51287207008/job/158429110787) |
| Secret scan | [Passed](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/51287406038/job/158429779633) | [Passed](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/51287207008/job/158429111494) |
| Terraform security scan | [Passed](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/51287406038/job/158429779613) | [Passed](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/51287207008/job/158429111550) |
| Quality gate | [Passed](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/51287406038/job/158430291291) as `Quality gate` | [Passed](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/51287207008/job/158429515325) as `Quality gate (push)` |

GitHub reported success for the secret scan in the push run but still listed its status as in progress. The quality gate that depends on it passed.

**Limits**

- The results were read from the pull request's check list. The logs were not reviewed. CI uses no provider cache, so a passing Terraform job implies a new provider download, but the log should confirm it.
- The runs show that the gate accepts success. Rejection of failed, cancelled and skipped jobs is shown only with synthetic results. The [enforcement tests](#enforcement-tests) cover real ones.
- The results apply to `5f0284f` only. Later commits, including corrections to this record, need a new run.

### Issue #7 merge and reviews

| Item | Record |
| --- | --- |
| Final revision | `d0120935e08feb27becf39f64d3787b678453155` in [pull request #8](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/8) |
| GitHub checks | All passed on that revision, 2026-12-23, in the [pull request run](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/51302327644) and the [branch push run](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/51302322177) |
| Merge | Squash merged into `dev` by the Owner as `50cf46894dba664b18bdee9c27c2beeda7e17e4e`, 2026-12-23, 10:07 UTC. The merged files are identical to the final revision. |
| Issue #7 | Closed, 2026-12-23, 10:21 UTC |

| Review of `d012093` | Time on 2026-12-23 | Outcome |
| --- | --- | --- |
| `vora-admin` | 10:04 UTC, before the merge | Approved. This account is the author of both commits, so the approval does not count as independent review. |
| `rasiniyashodara` | 10:20 UTC, after the merge | Approved with follow-ups and no blocking issues. The Owner confirmed on 2026-12-24 that this reviewer had no part in the implementation, is competent and was designated by the Owner. |

The follow-ups were to verify enforcement of the quality gate, resolve the [accepted scan findings](#accepted-scan-findings) before they expire, validate AWS deployment and state recovery before production use, and consider tests for failures of external dependencies and the Terraform Registry. The [enforcement results](#enforcement-results) cover the first one. The others remain open.

**Secret scan of the history:** after the merge, Gitleaks scanned the local Git history, 6 commits, and found no leaks. The original commits of older squash-merged pull requests were not part of that history and were not scanned, so this does not complete the [publication gate](security.md#publication-gate). A later scan on 2026-12-24 covered those commits and found no leaks. See [publication readiness](#publication-readiness).

### Publication readiness

**Status: public since 2026-12-24, by decision of the Owner.** The table records the evidence for each item of the [publication gate](security.md#publication-gate), checked on 2026-12-24. The scans found no secrets.

| Gate item | Evidence | Status |
| --- | --- | --- |
| Scope | At `c899da9`: three branches, no tags, 8 commits, pull requests #1, #3, #5 and #8 to #11, and Issues #2, #4, #6 and #7. There are 12 workflow runs, and no releases, workflow artifacts, deployments or Pages site. | Listed, 2026-12-24 |
| Secrets | Gitleaks 8.30.1 with default rules found no leaks in the history of all local branches, in the 9 commits listed in the pull requests, or in the text of issues, pull requests, comments and reviews. It also found none in the logs of all 94 jobs that ran in the 12 workflow runs. | Passed, 2026-12-24 |
| Confidentiality | No state, saved plan, variable or key file was ever committed. Commit metadata contains only GitHub `noreply` addresses. The retired AWS account number and state bucket name are absent from current files but remain in early history and in pull requests #3 and #5. History is not rewritten. | Accepted by the Owner, 2026-12-24. The retired AWS account is deactivated and deleted, as confirmed by the Owner. Its settings are not used now and will not be used again, so publication does not affect future projects. |
| Rights and license | Apache License 2.0 and `NOTICE` are present. The Owner confirms ownership of the code and documentation in this repository, or the right to publish them under the Apache License 2.0, including parts prepared with AI assistance. | Confirmed by the Owner, 2026-12-24 |
| Controls | [Rulesets verified](#enforcement-results) within their recorded limits, and the [settings readback](#repository-controls) | Active, 2026-12-24, including secret scanning, push protection and private vulnerability reporting |
| Review | `rasiniyashodara` approved [pull request #11](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/11), which includes this record, on `2648f68` | Completed, 2026-12-24 |
| Decision | The Owner approved and made the change to public, 2026-12-24. The GitHub Archive Program choice remains open. | Approved by the Owner, 2026-12-24 |

The recorded push history shows no force pushes, so no replaced commits were left out of the scans. After the change to public, a readback on 2026-12-24 showed all six rulesets, dependency alerts, secret scanning, push protection and private vulnerability reporting active. Blocking a merge to `main` on a failing check is not verified until the first release pull request.

### Accepted scan findings

The Owner approved these temporary exceptions on 2026-12-23 and acknowledged the residual risks.

| Finding | Severity | Resource in `infra/terraform/bootstrap/main.tf` | Reason | Residual risk |
| --- | --- | --- | --- | --- |
| AWS-0132: the bucket does not use a customer-managed key | High | `aws_s3_bucket_server_side_encryption_configuration.terraform_state` | [ADR 0002](decisions/0002-state-and-bootstrap.md) starts with S3-managed keys and adds customer-managed keys when separate key control is justified | Reduced control over the encryption key lifecycle |
| AWS-0089: the bucket has no access logging | Low | `aws_s3_bucket.terraform_state` | No log bucket exists yet. Audit logging is planned for the [operations phase](architecture.md#implementation-phases). | No S3 access logs for the state bucket |

- **Scope:** only these two resources. The approval does not extend to later resources or other projects. [`.trivyignore.yaml`](../.trivyignore.yaml) limits the exceptions to the file, and a separate CI step limits them to the resources.
- **Expiry:** 2027-06-30. CI then fails until the findings are fixed or reviewed again.
- **Reassessment:** required before live AWS deployment, even if that comes before the expiry date. CI cannot check this condition, so the [bootstrap guide](../infra/terraform/bootstrap/README.md#bootstrap-procedure) lists it as a precondition. **Completed by the Owner, 2026-12-25.** Both exceptions stay in place with the same scope and expiry. S3-managed keys already encrypt the state, and a customer-managed key adds a monthly cost. CloudTrail management events do not record access to state objects. To close AWS-0089, add access logging or [S3 data events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-data-events-with-cloudtrail.html) for the state bucket.

**Rollback:** revert the adoption change through a reviewed pull request and suspend agent work until an accepted baseline is restored. Reassess this record when a framework pin, agent path, permission, visibility, staffing or material risk changes.
