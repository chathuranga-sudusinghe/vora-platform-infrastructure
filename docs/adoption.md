# Adoption record

This record holds framework pins, the project profile, verification evidence and acceptance for VORA Platform Infrastructure.

**Status:** the Owner accepted the foundation at revision `31c2d4c`, 2026-12-22, and adopted the current framework versions on 2026-12-27. The [activation record](#activation-record) lists what is still to verify. Historical results are listed under [test evidence](#test-evidence).

## Framework baseline

These versions are in effect from 2026-12-27, 05:47 (UTC+05:30), by [Owner decision](#activation-record). On that date each tag was the highest release tag of its repository and resolved to the commit shown. The tags are unsigned, so the commit is the authoritative pin.

| Framework | Release | Commit | Applicability |
| --- | --- | --- | --- |
| [Central repository governance](https://github.com/chathuranga-sudusinghe/.github/tree/c9fa06ffd671a35823a057291087fb37ebedd527) | v1.4.0 | `c9fa06ffd671a35823a057291087fb37ebedd527` | Required. This is a personal-account repository. |
| [AI Agent Governance Framework](https://github.com/chathuranga-sudusinghe/ai-agent-governance-framework/tree/a38ceee57d0f743cd92b96d56c3bad8b0152cc07) | v3.3.0 | `a38ceee57d0f743cd92b96d56c3bad8b0152cc07` | Required. AI tools assist engineering work. The common core, general software and production service rules apply. |
| [AI/ML Engineering Framework](https://github.com/chathuranga-sudusinghe/ai-ml-engineering-framework/tree/88e7282fa96a0220a0846884f336ae12cbb0afe8) | v3.0.0 | `88e7282fa96a0220a0846884f336ae12cbb0afe8` | Voluntary and limited. Unchanged. See the scope below. |

Check for newer releases at each adoption or upgrade, and record the result here.

### Activation record

| Item | Record |
| --- | --- |
| Decision | On 2026-12-27 the Owner, Chathuranga Sudusinghe, adopted both new versions for this repository and activated the [solo review policy](#review-policy) locally |
| Effective | 2026-12-27, 05:47 (UTC+05:30) |
| Classification | Solo project with one maintainer. AI assistance does not change this. |
| Transition | **Final Owner decision, 2026-12-27:** the new versions and the solo review policy are active now, before pull request #15 is merged. No independent human review is required, including for this change. See [deviations](#deviations). |
| Prior pins | Central v1.2.0 at [`41ac62fe7359991391c0762fc62d3fc160713f85`](https://github.com/chathuranga-sudusinghe/.github/tree/41ac62fe7359991391c0762fc62d3fc160713f85) and AI Agent Governance v3.2.0 at [`409d624d8fefa2fe3a36835530df7f5a558be6d4`](https://github.com/chathuranga-sudusinghe/ai-agent-governance-framework/tree/409d624d8fefa2fe3a36835530df7f5a558be6d4), approved on 2026-12-22 for project commit `b1bb07621c267d375fd9e4295a5a70f6eb36109e` under [Issue #2](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/issues/2) |
| Tracking | [Issue #13](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/issues/13) |
| Accepted project revision | `904ef98`, merged as `28dddb8ebb33dcdd8f484c3f891961ff167cbfcd` in [pull request #15](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/15), 2026-12-27 |
| Checks | GitHub checks passed on `70ca090` and `904ef98`. Codex reviewed `70ca090`: one High, three Medium and two Low findings. The Owner decided the High finding as stated above. Codex reviewed `904ef98`: no High, two Medium and two Low findings. The wording findings are corrected in the next change, and the up-to-date check stays a [known gap](#known-gaps). |
| Fresh session | Passed in Claude Code from the root, 2026-12-27. The session named v3.3.0 and its commit without opening a file. |
| Rollback | Restore the prior pins and project commit `1a748bb` through a reviewed pull request. Suspend agent work until the Owner accepts the restored baseline. |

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
| Owner and staffing | [Chathuranga Sudusinghe](https://github.com/chathuranga-sudusinghe), sole maintainer. Solo project. |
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
| Claude Code in Claude Desktop, WSL2 (runtime 2.1.354) | Direct local implementation within approved scope, once verified | None specific to this project | Instruction loading from the root and scope refusal [passed](#verification-and-acceptance), 2026-12-24, before the current versions. Credential isolation not verified. | **Not yet verified.** Patch fallback, or edits the Owner explicitly directs to named files |
| Subagents, browser, desktop control, connectors, hosted sessions | Not used | None verified | Not tested | **Restricted** |
| Codex GitHub app | Connected by the Owner for AI-assisted pull request review. It can serve as the independent AI review when it took no part in the implementation. | Not recorded | The review of pull request #9 failed on a usage limit, 2026-12-24. No completed review observed. | **Connected by the Owner** |
| Agent issue writes, Git writes, AWS access | Prohibited | None verified | Not tested | **Owner only** |
| GitHub Actions, CI | Offline checks only, with a read-only token and no AWS access or project secrets | [CI workflow](../.github/workflows/ci.yml) in the repository. Repository settings are listed under [repository controls](#repository-controls). | [First runs passed](evidence/issue-7.md#issue-7-integrated-implementation), 2026-12-23. Merge blocking on `dev` and the rejection of direct pushes to `dev` and `main` [verified](#enforcement-results), 2026-12-24. | **Implemented, partly verified** |
| GitHub Actions, release and drift | Deploys approved plans of a published release, and checks for drift each day. Temporary AWS credentials through OIDC, one role for each environment. | [Release](../.github/workflows/release.yml) and [drift](../.github/workflows/drift.yml) workflows. The environments and AWS roles exist since 2026-12-27, with a [readback](evidence/issue-13.md#github-environments-and-pipeline-roles). | A successful release, a rejection, a caused failure, a recovery and a detected test drift had the [expected results](evidence/issue-13.md#first-release-evidence), 2026-12-27. A role request from another branch and the scheduled start are not tested. | **In use, partly verified** |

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

On 2026-12-27 the Owner directed the documentation updates that apply the current framework versions under [Issue #13](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/issues/13). They cover `AGENTS.md`, the root README, this record, the new `docs/evidence/` folder, the architecture, security, decision and reference records, and one link in the bootstrap guide. This does not verify the path.

Later on 2026-12-27 the Owner approved the identity bootstrap under the same issue: [ADR 0004](decisions/0004-identity-and-secrets.md), manual account controls, the recovery target, the two scan exceptions for the plan bucket, edits in `infra/terraform/`, `.trivyignore.yaml`, the CI workflow, the root README and `docs/`, and the CI, Terraform and runbook tests. After a [Codex review](evidence/issue-13.md#review), the Owner approved corrections to all eight findings, including moving audit logging to the `bootstrap` stack, and running the workflow, security and secret scans locally. After the second review the Owner also approved moving the alert topic to `bootstrap`, limiting alert rules to that topic and putting audit logging before the release pipeline. After the third review the Owner approved keeping all alerts in `bootstrap` and starting the pipeline with one release record. After a [full inspection](evidence/issue-13.md#review) by Codex the Owner approved three more corrections. This does not verify the path.

After the merge of pull request #16 on the same date, the Owner approved the release pipeline under the same issue: edits in `infra/terraform/`, `.github/workflows/`, `tests/ci/`, the root README and `docs/`, lock files for the two new stacks, the CI, Terraform and runbook tests, and local workflow, security and secret scans. The Owner decided that GitHub Actions deploys auditing with its own role and approval, which replaces the earlier decision to keep it in `bootstrap`. During the work the Owner approved five [scan exceptions](#accepted-scan-findings) for the `audit` stack, and corrections after five [Codex reviews](evidence/issue-13.md#review-of-the-release-pipeline). The Owner also approved in advance the correction of later blocking findings in the same files. New permissions, scan exceptions and design changes still need separate approval. This does not verify the path.

After the [AWS bootstrap](evidence/issue-13.md#aws-bootstrap-evidence) on the same date, the Owner approved direct edits to eight named files: the bootstrap guide, both runbook test files, `.trivyignore.yaml`, the security guide, this record, the reference register and the Issue #13 evidence. The approval also covers the format check, the CI tests and the runbook tests. The Owner then asked for private notes in a file that Git ignores, which added the `*.private.md` rule to `.gitignore`, and for the removal of account details from public files, which also changed the architecture record and the Issue #7 evidence. After a [Codex review](evidence/issue-13.md#review-of-the-bootstrap-corrections) the Owner directed the corrections, which add the status lines of the root README and the Terraform guide. After the [release review](evidence/issue-13.md#release-review) the Owner accepted three of its findings and approved corrections to two, in the pipeline script and its tests, the bootstrap guide, its test stand-in and runbook tests, the three `versions.tf` files, and the records in `docs/`. After the second round the Owner accepted the remaining risk of a late subscription count, and approved the other corrections, changes to the root README and guidance on rollback. After the [first release](evidence/issue-13.md#first-release-evidence) the Owner approved updates of the root README, the architecture, security, roadmap, reference and evidence records, this record, both Terraform guides, and ADRs 0002, 0003 and 0004 with its results. This does not verify the path.

On every path, the Owner retains control of commits, pushes, pull requests, merges, release authorization, AWS deployment authorization and final acceptance. Written rules guide the agent and do not provide technical isolation.

## Review policy

**In effect since 2026-12-27, by [Owner decision](#activation-record).** This is a solo project, so human review is optional for every change by the maintainer, including security, CI, agent instructions and releases. It follows [central policy v1.4.0](https://github.com/chathuranga-sudusinghe/.github/blob/c9fa06ffd671a35823a057291087fb37ebedd527/docs/repository-security.md#independent-ai-review-for-solo-projects) and [core §9](https://github.com/chathuranga-sudusinghe/ai-agent-governance-framework/blob/a38ceee57d0f743cd92b96d56c3bad8b0152cc07/docs/governance-core.md#solo-project-review).

Every pull request needs all of these before merge:

1. **Independent AI review.** At least one authorized AI tool reviews the final diff, read-only. It must differ from every AI tool that took part in the implementation. A new session of the same tool is not enough.
2. **Passing checks.** All required and applicable checks pass, and blocking findings are resolved.
3. **Owner approval.** The Owner approves the reviewed revision and decides the merge.

- **Record** the reviewing tool and version, reviewed and target revisions, findings and how they were resolved, check results, limits and Owner approval in the pull request.
- **Material revision:** repeat the AI review, the affected checks and the Owner approval.
- **Stable release or publication:** the Owner also approves the exact candidate before publishing.
- **Change that another person helped implement:** a qualified human who did not implement it must review the final diff before merge.

The Owner can still ask for a human review of any change. AI review is never recorded as human review. No second person checks a solo change, so a mistake that the Owner and the tools both miss can reach AWS.

### Earlier review rules

These rules no longer apply. They explain the reviews, exceptions and deviations recorded before 2026-12-27.

| Date | Rule or decision |
| --- | --- |
| 2026-12-22 | Central v1.2.0 applied. Its [sole-maintainer procedure](https://github.com/chathuranga-sudusinghe/.github/blob/41ac62fe7359991391c0762fc62d3fc160713f85/docs/repository-security.md#independent-review-for-sole-maintainer-repositories) required independent human review. |
| 2026-12-23 | The Owner confirmed that the central policy stayed in force without changes. The risk-based review policy remained inactive here. |
| 2026-12-24 | Local exception: the Owner's own review was enough for documentation-only changes that record evidence or status, after the required checks passed. All other changes still needed independent human review. |

### Governance profiles

**Status:** the Solo profile applies here, under the [review policy](#review-policy) above. Team and Enterprise are documented only.

| Profile | Suits | Review approach |
| --- | --- | --- |
| Solo | One maintainer | Review by a different AI tool, automated validation and Owner approval |
| Team | Several engineers sharing the work | Human peer review, and independent human review at designated gates |
| Enterprise | Organizational, contractual or regulatory requirements | Organizational approval, independent review, separation of duties and applicable compliance controls |

- Every profile keeps the common security safeguards, required checks, branch and tag protection, and Owner authority over releases, deployment and acceptance.
- AI-assisted review, automated validation, independent human review and Owner acceptance are separate kinds of evidence. One does not replace another.
- Changing the profile needs a recorded Owner decision and an update to this record.

## Repository controls

**Configured** means a setting is reported or observed. **Verified** means its effect was tested in this repository. Configuration alone is not evidence of enforcement.

The Owner reported four active rulesets on 2026-12-22. The descriptions show the intent of the matching [central templates](https://github.com/chathuranga-sudusinghe/.github/tree/41ac62fe7359991391c0762fc62d3fc160713f85/.github/templates/rulesets). On 2026-12-24 a readback confirmed that their saved targets, rules and bypass settings match the templates.

| Ruleset | Template intent | Configured | Enforcement verified |
| --- | --- | --- | --- |
| `protected-branch-integrity` | On `dev` and `main`, require pull requests and resolved conversations, and block deletion and force pushes | Active, readback matched | Pull request requirement [verified](#enforcement-results), 2026-12-24. Resolved conversations, deletion and force pushes: pending. |
| `owner-only-branch-updates` | Limit updates of `dev` and `main` to the repository administrator through pull requests | Active, readback matched | Direct pushes by the Owner are [blocked](#enforcement-results), 2026-12-24. Other people: pending. |
| `release-tag-protection` | Limit tag creation to the repository administrator | Active, readback matched | Creation by the Owner works in an [isolated repository](#enforcement-results), 2026-12-24. Blocking of other people: pending. |
| `release-tag-integrity` | Block tag changes and deletion | Active, readback matched | [Verified](#enforcement-results) in an isolated repository, 2026-12-24 |

The central template requires no native approvals, so GitHub may allow a merge without one. The [review policy](#review-policy) states which review applies.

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

**Status: active since 2026-12-24.** Merge blocking is [verified](#enforcement-results) on `dev` and pending on `main`. GitHub offers a check for selection only after it has run in the repository during the past seven days. The [first runs](evidence/issue-7.md#issue-7-integrated-implementation) took place on 2026-12-23.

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
| Blocking a merge to `main` when a check fails, and blocking of other people, are not verified | A misconfigured rule may go unnoticed | The first release pull request passed its checks, so it did not show the block on `main`. The Owner accepted this on 2026-12-27, because the same rule is [tested on `dev`](#enforcement-results) and the settings for `main` were read back. Test other people only when a second account is available. |
| No job from another branch has tried to use an environment or a role. Approval, rejection and the OIDC subject are [tested](evidence/issue-13.md#first-release-evidence). | A setting that allows too much could go unnoticed | It rests on the [readback](evidence/issue-13.md#github-environments-and-pipeline-roles) of the environments and the exact subject in the trust policies. Test it if the rules change. |
| Nothing reports that the daily drift check has stopped. GitHub disables schedules after 60 days without repository activity. | Drift could stay unnoticed | Check the last run in the monthly review |
| State migration, locking and recovery are [verified in AWS](evidence/issue-13.md#aws-bootstrap-evidence). Account rejection and the denial of requests without TLS were not tested there. How each corrected part of the guide was tested is [recorded](evidence/issue-13.md#corrections-to-the-guide). | A mistake in a part that has not run in AWS would appear only when the bootstrap is repeated | Run the guide as written at the next bootstrap, or in an isolated test account |
| The logs of the first GitHub runs have not been reviewed | The new provider download is implied by the passing jobs, not confirmed | Review the logs and record the result under [Issue #7](evidence/issue-7.md#issue-7-integrated-implementation) |
| A pull request can change the workflow and the scripts that check it, including the test rules and the quality gate | The gate finds failed or missing checks. It is not an independent security boundary. | Review every workflow change. A stronger trust policy belongs to a later sub-issue of Issue #6. |
| The state and plan buckets have no access logging and use S3-managed keys | Less audit detail and less control over encryption keys | [Reassessed](#accepted-scan-findings) for the state bucket on 2026-12-25 and for the plan bucket on 2026-12-27, and kept. Reassess both by 2027-06-30 at the latest. |
| No required check proves that a pull request to `dev` was tested against the latest `dev`. The ruleset allows an out-of-date branch, for the [reason above](#required-status-checks). [Core §13](https://github.com/chathuranga-sudusinghe/ai-agent-governance-framework/blob/a38ceee57d0f743cd92b96d56c3bad8b0152cc07/docs/governance-core.md#13-enforcement-layers) requires this check. | A change could pass alone and fail after the merge | Before each merge, the Owner confirms that `dev` has not moved since the last run, or starts a new run. Choose and test a technical control that also works for sync pull requests. |
| VORA Company Operating System clauses have not been reviewed here | Company-specific requirements may be missing | The Owner supplies applicable clauses before the affected decision is accepted |

## Deviations

| Date | Deviation | Impact | Correction |
| --- | --- | --- | --- |
| 2026-12-22 | An agent prepared draft files outside the repository without the approval required by core §7.1. | No Git state changed. No credentials were included. | The Owner applied the resulting patch. Temporary files now use the ignored root `tmp/`. Disposition of the external copies remains with the Owner. |
| 2026-12-23 | During Issue #6, an agent ran the Gitleaks file scan once on the whole working folder, so it also read ignored local files, including state from the retired account. | The scan ran locally, reported no findings and printed no file contents. Nothing was changed or sent. | Later scans used a copy of the tracked files. The [guide](../infra/terraform/README.md#checks) now says to scan a clean clone. |
| 2026-12-23 | The Owner made the repository public for a short time before the [publication gate](security.md#publication-gate) was complete. The start and end times were not recorded. | Code, Git history, pull requests and workflow logs could be viewed or copied. A later [secret scan](evidence/issue-7.md#issue-7-merge-and-reviews) of the local history found no leaks. The repository had no forks on 2026-12-24. Other copies cannot be ruled out. | The repository was made private again. The later publication is recorded under [publication readiness](#publication-readiness). |
| 2026-12-23 | Pull request #8 was merged before the required independent human review. The approval of `rasiniyashodara` came about 13 minutes later. | Agent instructions, CI validation and adoption changes reached `dev` without the review that the [review policy](#review-policy) requires first. | The later review covered the same revision and reported no blocking issues. The [rule changed](#review-policy) on 2026-12-27. |
| 2026-12-24 | The Owner approved making the repository public. | Content that the review might question was already visible, and copies cannot be ruled out. The scans found no secrets. | The review is part of [pull request #11](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/11). Its findings are resolved before the merge. |
| 2026-12-27 | The Owner put the current framework versions into effect before the remaining checks were complete and without an independent human review of the change. The [adoption procedure](https://github.com/chathuranga-sudusinghe/ai-agent-governance-framework/blob/a38ceee57d0f743cd92b96d56c3bad8b0152cc07/docs/project-adoption.md#5-record-adoption-and-future-updates) sets the effective date after verification and keeps the earlier rule until then. | No second person has checked the policy change. Codex reported this as a High finding on pull request #15. | Final Owner decision to accept this and keep the policy active. The [remaining checks](#activation-record) are completed before the merge. |
| 2026-12-26 | [Pull request #14](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/14) was merged with no review found on GitHub or in this record, as checked on 2026-12-27. | It changed the plan policy and kept the scan exceptions. It changed no code or permission. | Recorded. Later pull requests follow the [review policy](#review-policy). |
| 2026-12-27 | While writing the bootstrap guide, an agent ran a wrongly quoted shell command, which executed two example commands from the text instead of saving them. Both were `gh api --method PUT` requests to create an environment, with an empty repository name. Agents may not write to GitHub or call its API. | GitHub answered `404` to both, because the address named no repository. Nothing was created or changed. No AWS command ran and no secret was sent. | The command was stopped and the working tree checked. Before creating the environments on the same day, the Owner confirmed that the repository had none. |
| 2026-12-27 | While checking pull request #17, an agent ran `git fetch --dry-run`. [AGENTS.md](../AGENTS.md#git-and-github) reserves `fetch` for the Owner. | It contacted GitHub with the Owner's Git access. A later check showed the branch, commits and working tree unchanged. | Reported to the Owner on the same day. Agents use only the listed read-only Git commands. |
| 2026-12-27 | An agent used a subagent to read public Terraform source and documentation. [Execution paths](#execution-paths) restrict subagents. | It read five public pages. It received no project file or credential and changed nothing. | Reported to the Owner on the same day. The agent repeated the relevant source check directly. |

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
| Independent human review of the foundation revision | Required and pending under the [earlier rule](#earlier-review-rules). No completed review is recorded. The rule changed on 2026-12-27, which does not change this result. |
| Owner acceptance of the foundation | Accepted, 2026-12-22, at `31c2d4c2fcf0f15340203adae9a0050e44a58615` in [PR #3](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/3) |
| Owner acceptance of corrections made after `31c2d4c` | Pending. Record the final revision before merge. |
| Repository ruleset readback | Passed, 2026-12-24. See the [results](#enforcement-results). |
| Actions and Advanced Security readback and enforcement tests | Readback passed, 2026-12-24. See the [settings](#repository-controls). Enforcement tests: pending. |
| Issue #6 CI checks, run locally | Passed, 2026-12-22 and 2026-12-23. See the [evidence](evidence/issue-6.md#issue-6-ci-evidence). |
| Issue #7 Terraform test and quality gate checks, run locally | Passed, 2026-12-23. See the [first evidence](evidence/issue-7.md#issue-7-terraform-test-evidence), the [permanent tests](evidence/issue-7.md#issue-7-permanent-tests-and-provider-cache), the [review corrections](evidence/issue-7.md#issue-7-review-corrections) and the [second review corrections](evidence/issue-7.md#issue-7-second-review-corrections). |
| Owner acceptance of [ADR 0005](decisions/0005-reuse-and-versioning.md) | Accepted, 2026-12-23. Its unimplemented parts are listed there. |
| Owner acceptance of the `AGENTS.md` changes for Issue #7, and a fresh session that loads them | Pending |
| Codex technical review of Issue #7 | First review, 2026-12-23: changes required, four findings. [Corrected](evidence/issue-7.md#issue-7-review-corrections). |
| Second Codex review of Issue #7 | Reported by the Owner, 2026-12-23: changes required, two findings. [Corrected](evidence/issue-7.md#issue-7-second-review-corrections). |
| Final Codex review of the Issue #7 commit | Not done before the commit, as confirmed by the Owner on 2026-12-24 |
| Independent human review of Issue #7 | Approved after the merge, 2026-12-23, which is a [deviation](#deviations). The Owner confirmed on 2026-12-24 that `rasiniyashodara` is an independent, competent and designated reviewer. See the [reviews](evidence/issue-7.md#issue-7-merge-and-reviews). |
| Owner acceptance of Issue #7 | Pending |
| First GitHub Actions runs, on `5f0284f` | Passed, 2026-12-23, with both Terraform versions and the quality gate. See the [results](evidence/issue-7.md#issue-7-integrated-implementation). Log review: pending. |
| GitHub Actions run on the final revision of pull request #8 | Passed, 2026-12-23, on `d012093`. See the [merge record](evidence/issue-7.md#issue-7-merge-and-reviews). |
| Required status check and [enforcement tests](#enforcement-tests) | Passed, 2026-12-24, for every documented test. See the [results and their limits](#enforcement-results). |
| Independent human review of [pull request #11](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/11) | Changes requested by `rasiniyashodara`, 2026-12-24, on `c899da9`: fetch the remote references before checking the `main` to `dev` synchronization. [Corrected](architecture.md#synchronizing-main-into-dev). Changes requested again, 2026-12-24, on `242c887`: verify the security settings, state ownership explicitly and correct the publication status. See [publication readiness](#publication-readiness). Approved with no blocking issues, 2026-12-24, on the final revision `2648f6830ccf3bbf190f0f15e21b1a6666cf1458`. |
| Merge of [pull request #11](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/11) | Squash merged into `dev` by the Owner as `962bcaaa1e7cd93b8eebf9ee24cf42b76bad94d2`, 2026-12-24, 07:43 UTC, after the approval. All checks passed on the final revision, and the merged files are identical to it. |
| Owner acceptance of [pull request #11](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/11) | Accepted, 2026-12-24, at `2648f68`, before the merge. The Owner accepted two items as not yet verified: blocking a merge to `main` on a failing check, which the first release pull request will confirm, and blocking of people other than the Owner. |
| Owner acceptance of Issue #6 | Accepted, 2026-12-24. The Owner also accepted that the final AI-assisted review before the commit and the Issue #4 follow-up review were not done, and that the synchronization of `main` into `dev` has not been used yet. |
| Review of [pull request #16](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/16) and merge | Codex reported no blocking findings on `5007919c1cf37fba0d0b7cf82dbbfa4157ca58db`, 2026-12-27. Merged as `8bfc7189f073afe2081b95b8931a27bb3a5ebaa8`. Terraform 1.11.0 passed in CI. Recorded as reported by the Owner. |
| Release pipeline of Issue #13 and [pull request #17](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/17) | Tested offline and in CI, 2026-12-27. Codex: five reviews with changes required, all corrected, then no blocking findings. The Owner approved `cea05f63c0986cd5789ea1b124ac885a0e3dffe4`, which also accepts [ADR 0003](decisions/0003-release-delivery.md), [ADR 0006](decisions/0006-scheduled-drift-detection.md) and the changes to ADRs 0002 and 0004. Merged as `e70801bf51e96776918e9e41e26781ceb7cdd4e0`. See the [record](evidence/issue-13.md#merge-of-the-release-pipeline). Not deployed. |
| AWS bootstrap, GitHub environments and pipeline roles of Issue #13 | Completed by the Owner, 2026-12-27, at `4dd47e4`. The Owner accepted the state in S3 as authoritative after the migration changed its lineage. See the [evidence](evidence/issue-13.md#aws-bootstrap-evidence). |
| Release review and release `v0.1.0` of Issue #13 | Codex found no remaining blockers on `dde4768e0776d8164e18ecc7756a85a6fce8703c`, 2026-12-27. The Owner approved `c5ace8036d74dc8ba53fe956f19f2afb2a0d815f`, published `v0.1.0` and approved both plans. Rejection, failure, recovery and drift tests had the expected results. See the [evidence](evidence/issue-13.md#first-release-evidence). |

### Test evidence

The detailed records moved to separate files on 2026-12-27. Older links to this page lead to the matching row.

| Work | Evidence |
| --- | --- |
| <a id="issue-4-validation-evidence"></a><a id="issue-4-runbook-evidence"></a>Terraform bootstrap and runbook | [Issue #4](evidence/issue-4.md) |
| <a id="issue-6-ci-evidence"></a>Continuous integration | [Issue #6](evidence/issue-6.md) |
| <a id="issue-7-terraform-test-evidence"></a><a id="issue-7-permanent-tests-and-provider-cache"></a><a id="issue-7-review-corrections"></a><a id="issue-7-delivery-scope"></a><a id="issue-7-second-review-corrections"></a><a id="issue-7-integrated-implementation"></a><a id="issue-7-merge-and-reviews"></a>CI tests, quality gates, merge and reviews | [Issue #7](evidence/issue-7.md) |
| Pipeline identity, plan storage, secrets access, the release pipeline, the AWS bootstrap and the first release | [Issue #13](evidence/issue-13.md) |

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

The recorded push history shows no force pushes, so no replaced commits were left out of the scans. After the change to public, a readback on 2026-12-24 showed all six rulesets, dependency alerts, secret scanning, push protection and private vulnerability reporting active. Blocking a merge to `main` on a failing check is still [not verified](#known-gaps).

### Accepted scan findings

The Owner approved these temporary exceptions on 2026-12-23 and acknowledged the residual risks. On 2026-12-27 the Owner approved the same two exceptions for the plan bucket in `plan_storage.tf`: `aws_s3_bucket_server_side_encryption_configuration.terraform_plans` and `aws_s3_bucket.terraform_plans`. Saved plans have a [short retention](../infra/terraform/bootstrap/README.md#controls).

| Finding | Severity | Resource in `infra/terraform/bootstrap/main.tf` | Reason | Residual risk |
| --- | --- | --- | --- | --- |
| AWS-0132: the bucket does not use a customer-managed key | High | `aws_s3_bucket_server_side_encryption_configuration.terraform_state` | [ADR 0002](decisions/0002-state-and-bootstrap.md) starts with S3-managed keys and adds customer-managed keys when separate key control is justified | Reduced control over the encryption key lifecycle |
| AWS-0089: the bucket has no access logging | Low | `aws_s3_bucket.terraform_state` | Access logs would need another log bucket with the same finding. The [audit stack](../infra/terraform/audit/) records changes to the bucket. | No S3 access logs for the state bucket |

On 2026-12-27 the Owner also approved five exceptions for the `audit` stack:

| Finding | Resource in `infra/terraform/audit/` | Reason | Residual risk |
| --- | --- | --- | --- |
| AWS-0132: no customer-managed key for the log bucket | `aws_s3_bucket_server_side_encryption_configuration.audit_logs` in `trail.tf` | As for the state bucket | Reduced control over the encryption key lifecycle |
| AWS-0015: no customer-managed key for the trail | `aws_cloudtrail.audit` in `trail.tf` | S3-managed keys encrypt the log files | The same |
| AWS-0089: no access logging for the log bucket | `aws_s3_bucket.audit_logs` in `trail.tf` | Access logs would need another log bucket with the same finding | No record of who reads log files |
| AWS-0162: the trail does not send events to CloudWatch Logs | `aws_cloudtrail.audit` in `trail.tf` | EventBridge raises the alerts | No log search in CloudWatch |
| AWS-0095: the alert topic is not encrypted | `aws_sns_topic.alerts` in `alerts.tf` | EventBridge needs access in the key policy, and the policy of an [AWS-managed key](https://docs.aws.amazon.com/kms/latest/developerguide/concepts.html) cannot be changed. The current stacks and their configuration put no secret value in a message. An approval message can contain the full plan, with the account ID and resource names. | Messages, including plans, are not encrypted with a KMS key at rest |

- **Scope:** only the resources listed here. The approval does not extend to later resources or other projects. [`.trivyignore.yaml`](../.trivyignore.yaml) limits the exceptions to the files, and a separate CI step limits them to the resources.
- **Expiry:** 2027-06-30. CI then fails until the findings are fixed or reviewed again.
- **Reassessment of the state bucket:** required before live AWS deployment, even if that comes before the expiry date. CI cannot check this condition, so the [bootstrap guide](../infra/terraform/bootstrap/README.md#bootstrap-procedure) lists it as a precondition. **Completed by the Owner, 2026-12-25.** Both exceptions stay in place with the same scope and expiry. S3-managed keys already encrypt the state, and a customer-managed key adds a monthly cost. CloudTrail management events do not record access to state objects. To close AWS-0089, add access logging or [S3 data events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-data-events-with-cloudtrail.html) for the state bucket.
- **Reassessment of the plan bucket and the audit stack:** **completed by the Owner, 2026-12-27**, before the first `apply`. All seven exceptions stay in place with the same scope and expiry. A customer-managed key adds a monthly cost, and CloudTrail event history can be searched without CloudWatch Logs. The full plan stays in the approval message. Reconsider this and AWS-0095 before a service with secrets is added.

**Rollback:** revert the adoption change through a reviewed pull request and suspend agent work until an accepted baseline is restored. Reassess this record when a framework pin, agent path, permission, visibility, staffing or material risk changes.
