# Issue #7 evidence: CI tests and quality gates

Historical record, moved from the [adoption record](../adoption.md) on 2026-12-27. The text is unchanged except for links and heading levels. "This record" and "this section" refer to the adoption record as it was then. Current status is in the adoption record.

## Issue #7 Terraform test evidence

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
| Terraform configuration, lock file and tests | Unchanged. Same fingerprint as [Issue #4](issue-4.md#issue-4-validation-evidence). |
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

## Issue #7 permanent tests and provider cache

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

The Terraform configuration, lock file and tests still have the [Issue #4](issue-4.md#issue-4-validation-evidence) fingerprint.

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

## Issue #7 review corrections

This is historical evidence for the digests below. The [second review corrections](#issue-7-second-review-corrections) changed both files in `tests/ci/`.

The Codex review confirmed the results above and reported four findings. The corrections were checked locally on 2026-12-23 on the same base commit. **No GitHub Actions run has taken place.**

| Finding | Correction |
| --- | --- |
| Malformed results could pass | The script checks the structure and types of every result it uses. It rejects text or objects in place of run lists, repeated tests and keys, and counts that are negative, Boolean or not whole numbers. |
| Local scratch and copy boundaries were incomplete | Local runs use only a checked `tmp/`. CI selects the runner's folder explicitly. Only listed kinds of [stack files](../../infra/terraform/README.md#stack-files) are copied, protected files and symbolic links stop the run before anything is read, and new Terraform files are included with a warning. |
| Provider integrity depended on the user's CLI configuration | Terraform runs with its own home folder, CLI configuration and short list of variables. The script locks the shared cache folder for the whole run. |
| Invalid output bytes could hide the exit status | Output is captured as bytes, and the exit status is checked before the results are read. Invalid text in successful output fails. |

| File | SHA-256 |
| --- | --- |
| `.github/workflows/ci.yml` | `78926296612169cbfa5f744c6f434f893ff8d1ba714c59d0c0bbf2537a5a07b3` |
| `tests/ci/terraform_checks.py` | `5729890baac6aa97572140076ae6749acd71246764c6710b37546dcc07509381` |
| `tests/ci/test_ci.py` | `58b20d5afdf80bfa1e77ef2aeacda44c6fbb7cd69a0f3dd880e209bbd8a1b1e2` |

The Terraform configuration, lock file and tests still have the [Issue #4](issue-4.md#issue-4-validation-evidence) fingerprint.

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

## Issue #7 delivery scope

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

## Issue #7 second review corrections

The second Codex review reported two findings. The corrections were checked locally on 2026-12-23 on the same base commit. **No GitHub Actions run has taken place.**

| Finding | Correction |
| --- | --- |
| Unsupported progress values and numbers such as `NaN` were accepted | Only the progress values that the source code of both Terraform versions writes are accepted, for runs and for files. A status is accepted only on a completed result. `NaN`, infinite numbers and numbers too large to store are rejected anywhere in the output. |
| Discovery did not follow all Git exclusions, and any exclusion could approve `tmp/` | New files are listed with `--exclude-standard`. `tmp/` is accepted only if the `/tmp/` rule in the root `.gitignore` is the one that applies. |

| File | SHA-256 |
| --- | --- |
| `tests/ci/terraform_checks.py` | `315588db3e43c700ed91c500becfc1763344bd679d9762e2d0fe756c33b89496` |
| `tests/ci/test_ci.py` | `c2f76d0ba8662c4b886f6eed346f6c689b652c6b3ae992b41eb33a1eafa7aa0c` |

`AGENTS.md` and both workflow versions keep the digests recorded above. The Terraform configuration, lock file and tests still have the [Issue #4](issue-4.md#issue-4-validation-evidence) fingerprint.

| Check | Result |
| --- | --- |
| `python3 -I tests/ci/test_ci.py` with Terraform 1.17.3 and 1.11.0 | Passed, 43 tests with each version, with the combined and the Issue #7 workflow |
| The new tests against the previous script | Failed as intended, for both findings |
| 71 rules weakened one at a time in disposable copies | The tests failed for all 71. The unchanged control passed. An earlier round found one gap in the tests, which was closed. |
| `python3 -I tests/ci/terraform_checks.py` with Terraform 1.17.3 and 1.11.0, started together | Passed, 25 of 25 mock tests with each version |
| Provider source | Shared cache in both runs. This is cached initialization. The cached files and the lock file did not change. |

The Git tests use small synthetic repositories in `tmp/`, written as plain files without a Git command, and synthetic user settings. The Owner's Git settings were not changed.

**Limits:** the earlier [limits](#issue-7-review-corrections) still apply. A Terraform file that a personal Git exclusion covers is left out of a local run without a warning, although CI would check it once it is committed.

## Issue #7 integrated implementation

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
- The runs show that the gate accepts success. Rejection of failed, cancelled and skipped jobs is shown only with synthetic results. The [enforcement tests](../adoption.md#enforcement-tests) cover real ones.
- The results apply to `5f0284f` only. Later commits, including corrections to this record, need a new run.

## Issue #7 merge and reviews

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

The follow-ups were to verify enforcement of the quality gate, resolve the [accepted scan findings](../adoption.md#accepted-scan-findings) before they expire, validate AWS deployment and state recovery before production use, and consider tests for failures of external dependencies and the Terraform Registry. The [enforcement results](../adoption.md#enforcement-results) cover the first one. The others remain open.

**Secret scan of the history:** after the merge, Gitleaks scanned the local Git history, 6 commits, and found no leaks. The original commits of older squash-merged pull requests were not part of that history and were not scanned, so this does not complete the [publication gate](../security.md#publication-gate). A later scan on 2026-12-24 covered those commits and found no leaks. See [publication readiness](../adoption.md#publication-readiness).
