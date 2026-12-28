# Issue #13 evidence: pipeline identity, release pipeline, AWS bootstrap and first release

Work under [Issue #13](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/issues/13). Current status is in the [adoption record](../adoption.md).

## Identity bootstrap validation evidence

The checks ran locally on 2026-12-27 with Terraform 1.17.3 and AWS provider 6.75.0, on uncommitted changes based on `28dddb8`. The provider is mocked. **Nothing was created in AWS, and no AWS credential was used.**

| Check | Result |
| --- | --- |
| `terraform fmt -check -recursive infra/terraform` | Passed |
| `python3 -I tests/ci/terraform_checks.py` | Passed: 39 Terraform tests, 14 of them new |
| `python3 -I tests/ci/test_ci.py` | Passed: 43 tests |
| `python3 -I infra/terraform/bootstrap/tests/runbook/test_runbook.py` | Passed: 27 tests |
| `actionlint` on the CI workflow | Passed |
| `trivy config` with the accepted exceptions | Passed. Without them it reports only AWS-0089 and AWS-0132 on the state and plan buckets. |
| Account IDs, access keys, email addresses and private keys in changed files | None found. Account IDs are synthetic. |
| Terraform 1.11.0 | Not run locally. Passed later in CI for [pull request #16](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/16). |

### Deliberate weakening

Each change was made alone and then reverted. The Terraform tests failed every time, as they should.

| Weakening | Result |
| --- | --- |
| Wildcard in the OIDC subject | Test failed |
| `StringLike` instead of `StringEquals` in the trust policy | Test failed |
| Permission boundary removed from the roles | Test failed |
| Platform state added to the plan role's `StorePlan` statement | Test failed |
| Delete permission added for the release record | Test failed |
| Wildcard instead of the exact release record name | Test failed |
| SNS allowed by the boundary | Test failed |
| Every Systems Manager action allowed by the boundary | Test failed |
| IAM allowed by the boundary | Test failed |
| Another bucket allowed by `DenyOtherStorage` | Test failed |
| `DenyStateBucketChanges` weakened | Test failed |
| One public access block turned off on the plan bucket | Test failed |
| Lifecycle filter limited to one prefix | Test failed |
| Lifecycle filter limited by object size | Test failed |
| Secrets policy open to every environment of a project | Test failed |

### Review

Codex reviewed the first version before the commit, on 2026-12-27. The content had the fingerprint `13b4a55f2499b54ff5fa5542988f4e72dc7ba408a446281f6894da83cddd9966`, which is the SHA-256 of the sorted SHA-256 list of all changed files. Result: changes required, with three High, four Medium and one Low finding. All were accepted for correction.

| Finding | Correction |
| --- | --- |
| High: the deploy role could grant itself access to audit logs through the bucket policy | The pipeline roles have no audit access. Audit logging moves to `bootstrap`. |
| High: a bucket prefix of `vora-audit` could give the deploy role control of state or plan storage | The roles cannot change any bucket. The boundary denies all other storage explicitly. |
| High: the deploy role could interrupt log delivery and shorten retention | As above. CloudTrail is denied. |
| Medium: name prefixes also matched unrelated resources | Every resource has an exact name |
| Medium: session tags could replace the tags of a role that reads secrets | Requirement [documented](../../infra/terraform/bootstrap/README.md#project-secrets). It cannot be tested until such a role exists. |
| Medium: environments were protected after the trust was created | Protection is now the [first step](../../infra/terraform/bootstrap/README.md#github-access) |
| Medium: tests missed some weaker policies and expiry rules | Tests compare the complete policies and check the lifecycle filters |
| Low: two claims were too broad | Terraform 1.11.0 is recorded as pending for the new tests, and the scan exceptions are reassessed for each bucket |

Codex reviewed the corrected version on the same day, with the fingerprint `d3b8df383c658cf19d01c0c692177681644461a88e4acdde46f82ee192f24273`. Seven findings were resolved. The session tag finding stays partly open until a role that reads secrets exists. Result: changes required, with two new Medium findings. Both were accepted for correction.

| Finding | Correction |
| --- | --- |
| Medium: the deploy role could share the alert topic with another account | The pipeline roles have no SNS access. The topic moves to `bootstrap`. |
| Medium: a deployment could happen before the audit trail exists | The trail is part of phase 4 and a [prerequisite](../../infra/terraform/bootstrap/README.md#github-access) for the pipeline roles |

The third review, with the fingerprint `87db090c3b60f0672219cd1bdc8243bf72237858abac6e5ff599f6b57e47e93d`, found the order resolved and one new Medium finding. Result: changes required.

| Finding | Correction |
| --- | --- |
| Medium: failed alerts could go to a dead-letter queue in another account | The pipeline roles have no access to alerts. Rules, targets and topic all move to `bootstrap`. The pipeline starts with the [release record](../architecture.md#terraform-structure). |

Codex then inspected all 45 files, with the fingerprint `482f2898f03eabfdb6cfcad5d81c22c9a1c90baf9d85d37a97ecb770e278a7a1`. The dead-letter queue finding is resolved. Four points were marked to fix before the commit:

| Finding | Result |
| --- | --- |
| The deploy role could delete the release record | Permission removed |
| The first plan could fail with 403 while no platform state exists | Both roles can list the state bucket. They see object names of other stacks, not contents. A [check in AWS](../../infra/terraform/bootstrap/README.md#github-access) before the first release is required. |
| Plan expiry was described as exact | Wording corrected and source added |
| The Trivy check link could not be opened | Not confirmed. The link returned status 200 on 2026-12-27 and is unchanged. |

Suggestions to reduce duplication and shorten the documents are left for a later change.

For the release pipeline, Codex also suggested binding approval to the exact plan object version and its digest. The [release pipeline](#release-pipeline-validation-evidence) does this.

### Merge

| Item | Record |
| --- | --- |
| Pull request | [#16](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/16) |
| Reviewed revision | `5007919c1cf37fba0d0b7cf82dbbfa4157ca58db` |
| Codex result | No blocking findings. Chathuranga Sudusinghe ran the review, and its text is not public. |
| Checks | Passed in CI, including Terraform 1.11.0, checked by Chathuranga Sudusinghe |
| Merge | `8bfc7189f073afe2081b95b8931a27bb3a5ebaa8` in `dev` |

### Limits

These limits applied when the checks ran. On 2026-12-27, the [denied-access checks](#aws-bootstrap-evidence) passed in the IAM policy simulator, and the [`v0.1.0` release](#first-release-evidence) confirmed the OIDC subject with real tokens.

- Mock tests do not show how AWS evaluates the policies. The [denied-access checks](../../infra/terraform/bootstrap/README.md#github-access) in the new account were pending.
- The deploy role's permissions were written before the `platform` stack existed. The mock tests of the release pipeline cannot show whether AWS needs more.
- The OIDC subject had not been compared with a real token.

## Release pipeline validation evidence

The checks ran locally on 2026-12-27 with Terraform 1.17.3 and AWS provider 6.75.0, on uncommitted changes based on `8bfc718`, after the [review corrections](#review-of-the-release-pipeline). The provider and the AWS CLI are replaced by stand-ins. **Nothing was created in AWS, no workflow ran, and no AWS credential was used.**

| Check | Result |
| --- | --- |
| `terraform fmt -check -recursive infra/terraform` | Passed |
| `python3 -I tests/ci/terraform_checks.py` | Passed: 56 Terraform tests, 42 in `bootstrap`, 9 in `audit` and 5 in `platform` |
| `python3 -I tests/ci/test_ci.py`, which includes the [pipeline tests](../../tests/ci/test_pipeline.py) | Passed: 78 tests |
| `python3 -I infra/terraform/bootstrap/tests/runbook/test_runbook.py` | Passed: 27 tests |
| `actionlint` on all three workflows | Passed |
| `trivy config` with the accepted exceptions | Passed. Without them it reports exactly the nine [accepted findings](../adoption.md#accepted-scan-findings). |
| `gitleaks dir` | No leaks found in the working folder |
| Terraform 1.11.0 | Not run locally. [Passed in CI](#merge-of-the-release-pipeline). |

### Weakening the release pipeline

Each change was made alone, on a temporary copy or in memory.

| Part | Changes | Result |
| --- | --- | --- |
| Terraform: trust, role policies, boundaries, log bucket, trail, alert rules, topic and forwarder | 41 | Tests failed every time |
| Pipeline commands and workflows: plan binding, approvals, order, privacy of the output, delivery check, drift and messages | 31 | Tests failed for 30. One change, ignoring a stopped trail, was not noticed. The two tests were corrected and now fail for it. |
| Review corrections: plan text version, version IDs, subscription, delivery age, first deployment, report job and alert rules | 22 | Tests failed every time |
| Second review corrections: plan code, plan in the message, version IDs and drift message | 18 | Tests failed every time |
| Third review corrections: message size and plan code | 9 | Tests failed every time |
| Fourth review corrections: time limit for messages | 4 | Tests failed every time |

The permission boundaries have 5,509 (`audit`), 4,676 (`plan`) and 2,842 (`deploy`) characters. The [limit is 6,144](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_iam-quotas.html).

### Review of the release pipeline

Codex reviewed the uncommitted changes on 2026-12-27, with the fingerprint `7f3a0a32fb727429b6288745361e66d4caeb2eb40f6fb208bed3654dde54283c`. Result: changes required, with ten findings. The corrections are below.

| Finding | Correction |
| --- | --- |
| High: the Owner could read another plan text than the one that belongs to the applied plan | The run and the message name its exact object version. The second review completed this. |
| High: a release that fails the first check still got AWS credentials | The report job runs only after that check has passed |
| Valid S3 version IDs were refused | The accepted characters were widened. The second review completed this. The digest check is unchanged. |
| A queued release can be cancelled | Documented, not changed. actionlint 1.7.12 rejects the longer queue setting. |
| Root alerts missed read-only events | A separate rule matches every management event of the root user |
| The audit check accepted an old delivery or another subscriber | The drift check limits the age to two days, and both checks read the Owner's own subscription |
| The drift check failed before the first deployment | It skips only while the record and the `platform` state are both missing |
| Plan retention was described as a deadline | Wording corrected |
| The privacy text was too broad | It now lists what is public and what is masked |
| The account type can block multi-Region features | Added as a prerequisite. This account has the advanced sign-up. |

Codex reviewed the corrected version on the same day, with the fingerprint `f3bad717bd0d4d7ace8b83805bf0ec56d805c4cffb0a43f69d59a8a9e2b58123`. Six findings were resolved and four partly resolved. Result: changes required, with one new finding. The findings were accepted for correction, and the design changed to automation with a human decision instead of manual steps.

| Finding | Correction |
| --- | --- |
| High: after a re-run, a message from an earlier attempt could be read for the plan that waits now | The pipeline puts the same plan code in the message and in the name of the waiting job. The message now contains the full plan if it fits, so it need not be fetched from AWS. |
| Version IDs outside ASCII were refused | Every printable, single-line UTF-8 ID of up to 1,024 bytes is accepted |
| The queue text promised too much | It now says that the last run to join the queue is kept, and covers re-runs |
| Two documents and two file headers missed public plan details | Plan code, key and object versions added |
| New: a failed state lookup stopped the drift check without a message | Both lookups use the same message. The skip before the first deployment is unchanged. |

The third review, with the fingerprint `9461204ece0e4822900b6cde86b2555ee0fe0505fb9363f82023d628828b2567`, found three points resolved and three open. Result: changes required. The findings were accepted for correction, and so were later blocking findings in the same files.

| Finding | Correction |
| --- | --- |
| A long list of changes could make the message too large and stop the release before the approval | The limit covers the complete message. A longer one is replaced by a short one, and a message that cannot be sent never stops the release. |
| Two plans could share the eight characters of the code | The code also has the number of the attempt |
| A newer release does not always contain the earlier ones | The text now says that each run deploys the commit of its own tag |

The fourth review, with the fingerprint `d33cdd86013b85a0b3f9cef1ada524d1b42af460b0be6bbf1ecf16e5d9498499`, found two points resolved and two partly resolved. Result: changes required. They were corrected under the same decision.

| Finding | Correction |
| --- | --- |
| A message service that does not answer could use up the time of the plan job | The pipeline waits at most 60 seconds, shows a warning and continues |
| The approval text assumed that every message arrives and that every re-run changes the code | It now covers a missing message and a partial re-run that keeps its plan and code |

The fifth review, with the fingerprint `0dd04266c59c19e06e8867975ee82096747653d4681df52df70cce1513e373e7`, confirmed the time limit and found two wrong statements. Result: changes required.

| Finding | Correction |
| --- | --- |
| The guide said that only the first approval can need the plan bucket | Removed. The guide, the architecture and the security guide now cover a missing message. |
| After a timeout, the warning said that no message was sent, which the pipeline cannot know | The warning says that delivery is not confirmed. The success line says only that Amazon SNS accepted the message. |

The sixth review, with the fingerprint `f33650b73ccd216e37feb5b892b18575b93ccef92c27d5a3030c299f8d570239`, covered the last corrections. Result: no blocking findings.

### Merge of the release pipeline

| Item | Record |
| --- | --- |
| Pull request | [#17](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/17) |
| Reviewed revision | `cea05f63c0986cd5789ea1b124ac885a0e3dffe4`. Its files have the fingerprint of the sixth review. |
| Checks | All 16 passed, including Terraform 1.11.0, in the [pull request run](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/52055399035) and the [branch run](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/52055319458) |
| Owner approval | 2026-12-27, for that revision |
| Merge | `e70801bf51e96776918e9e41e26781ceb7cdd4e0` in `dev`, 2026-12-27, 04:19 UTC, with the same files |

### Limits of the release pipeline evidence

- When these checks ran, no release, approval, message, alert or drift check had run on GitHub or in AWS. The [first release](#first-release-evidence) followed later on the same day.
- The GitHub environments did not exist when these checks ran. They were [created later](#aws-bootstrap-evidence) on the same day. Their protection cannot be tested offline.
- The order of real log delivery, email confirmation and alert forwarding is based on documentation.
- The audit role [can weaken audit settings](../security.md#limits-of-the-audit-role).
- Codes, keys, object versions and digests of plans appear in public logs.

## AWS bootstrap evidence

The Owner ran the [guide](../../infra/terraform/bootstrap/README.md#bootstrap-procedure) on 2026-12-27, at `4dd47e4`, with Terraform 1.17.3. Account details stay in the Owner's private record.

| Check | Result |
| --- | --- |
| Buckets created and state migrated | Passed |
| Remote state comparison | **Failed as written.** The migrated state had a new lineage and serial 1. Resources and outputs were identical, S3 held one version, and a plan showed no changes. Decision: the state in S3 is authoritative, because resources and outputs were identical. |
| Lock test | **Failed as written**, because `terraform console` [takes no lock](https://github.com/hashicorp/terraform/blob/v1.17.3/internal/command/arguments/console.go). Passed with two plans: one got the lock and the other failed with `PreconditionFailed`. |
| Recovery of a recorded version | Passed |
| Restore drill | Passed in 149 seconds. The bootstrap state did not change. |
| <a id="github-environments-and-pipeline-roles"></a>GitHub environments and immutable releases | Readback matches the [guide](../../infra/terraform/bootstrap/README.md#create-and-protect-the-environments) |
| OIDC provider and pipeline roles | Created. The next plan showed no changes. |
| Denied-access checks with the IAM policy simulator | Passed: 33 checks |

The cause of the new lineage is not confirmed. OpenTofu has a [report of the same effect](https://github.com/opentofu/opentofu/issues/4931).

### Corrections to the guide

After the run, the guide changed the comparison after migration, the lock test, the check of the backend settings, the GitHub setup and the access checks. It also moved the alert test before the approval of `platform`.

| Corrected part | Tested |
| --- | --- |
| Comparison after migration, backend settings, lock test and access checks | Offline, with stand-ins for `aws` and `terraform`. Not run in AWS as written. |
| Three checks that no role can delete a version of a state | Offline only. The run in AWS had 33 checks, and the guide now has 36. |
| GitHub setup and readback | Run on GitHub with the same requests. Not covered by an offline test. |
| Alert test before the approval of `platform` | Passed in AWS with the [first release](#first-release-evidence) |

| Check, run locally on 2026-12-27 on uncommitted changes based on `4dd47e4` | Result |
| --- | --- |
| `terraform fmt -check -recursive infra/terraform` | Passed |
| `python3 -I tests/ci/test_ci.py` | Passed: 78 tests |
| `python3 -I infra/terraform/bootstrap/tests/runbook/test_runbook.py` | Passed: 43 tests, 16 of them new |

In 30 selected cases, one check or value in the guide was weakened or changed alone, in memory. The runbook tests failed every time, as they should. This does not show that they notice every possible change.

### Review of the bootstrap corrections

Codex reviewed the uncommitted changes on 2026-12-27, with the fingerprint `b3bf19371646ca670b5b05ff1c928a669b73e70ceb8a71073a5cb9cf29d83b5b`. Result: changes required.

| Finding | Correction |
| --- | --- |
| High: a space inside a backend setting was not noticed | The settings are compared byte for byte |
| High: the comparison after migration accepted several versions, and a lower serial with the same lineage | It requires one version, compares that exact version with what Terraform reads, and accepts a lower serial only with a new lineage |
| Medium: the lock test could pass on another state key | It checks the backend of both checkouts and the path of the lock |
| Medium: the access checks could pass when incomplete, and did not separate explicit from implicit denials | It requires the exact number and the exact decision. Checks for deleting state versions are added. |
| Low: offline coverage was overstated and status lines were outdated | Corrected here, in the root README, the architecture and the Terraform guide |
| Low: the reason for AWS-0095 was too broad, and the approval of `.gitignore` was not recorded | Limited to the current stacks, and recorded |

The second review, with the fingerprint `30293e7631710796f8daa0d76c5bb76fff5d6555b38d1e90d46b7c4651ad621e`, found four of the six findings resolved. Result: changes required.

| Finding | Correction |
| --- | --- |
| Medium: a repeated access check could hide a missing one | Repeated and empty lines fail |
| Medium: the guide described how the Owner signs in | Moved to the Owner's private record |
| Low: two safeguards had no test, and the text on weakened checks was too broad | Tests added and text limited |
| Low: status summaries disagreed | They now link to the detailed record, and the first deployment is shown as an early release |

The third review, with the fingerprint `37c21f365d27ec8d9f28290a1e6675f7db8b03cc699109afa1ea828845da504d`, found one blocking point. Result: changes required.

| Finding | Correction |
| --- | --- |
| Medium: one access check in the guide could be replaced by another without notice | A test compares the guide with the exact approved set of 36 checks and decisions |
| Low: the root README called `v1.0.0` the only planned release | Corrected |

The fourth review, with the fingerprint `67af3cbd1f8989a10ba950c250c825caa1bc51a84e3453cda7c028ba6ebcb4fd`, found one blocking point and confirmed that the 36 checks match the guide and the policies. Result: changes required.

| Finding | Correction |
| --- | --- |
| Medium: the new test did not compare the account, Region and service of a resource | It compares complete resource names (ARNs). The stand-in for `aws` also rejects a role in another account. |

The last check of that correction, with the fingerprint `1136047ce0d6220a0bf0a2959f0157ba5d0c8958a83241c542689ce43e311cd9`, had no blocking findings. The Owner approved `c1b390b03fc5842e8b9bf878a2761cf9d1bbfd01`, and [pull request #19](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/19) was merged as `f8ae2e92892805733e2497a07e8d3c3dc2210d83`.

### Release review

Codex reviewed `f8ae2e92892805733e2497a07e8d3c3dc2210d83` against `main` on 2026-12-27, before the first release. Result: blocked, with five findings. Decisions:

| Finding | Decision |
| --- | --- |
| High: the audit role can weaken auditing | Accepted before, in [ADR 0002](../decisions/0002-state-and-bootstrap.md#consequences), and kept |
| High: the audit role can subscribe another address, which nobody would notice | Corrected. A second subscription fails the check, and the message leaves out the plan when the count shows one. |
| High: a matching code does not prove that the plan in the message is genuine | Accepted for `platform` plans, in [ADR 0003](../decisions/0003-release-delivery.md#consequences). `audit` plans are read in the plan bucket. |
| High: the audit trail is not checked again after the approval of `platform` | Accepted while `platform` holds only the release record, in [ADR 0003](../decisions/0003-release-delivery.md#consequences) |
| Medium: no procedure for an interrupted first release | Corrected with a [recovery procedure](../../infra/terraform/bootstrap/README.md#recover-an-interrupted-release), tested offline only |

| Check, run locally on 2026-12-27 on uncommitted changes based on `f8ae2e9` | Result |
| --- | --- |
| `terraform fmt -check -recursive infra/terraform` | Passed |
| `python3 -I tests/ci/test_ci.py` | Passed: 82 tests, 4 of them new |
| `python3 -I infra/terraform/bootstrap/tests/runbook/test_runbook.py` | Passed: 47 tests, 4 of them new |

In 17 selected cases, one of the new checks was removed or weakened alone, in memory. Two cases were not noticed at first, so tests were added. After that the tests failed every time, as they should.

Codex reviewed these corrections with the fingerprint `7e6dc6df90a67c6f13a5fbe52e02c44f245addeff1bf8c9c4c34fba3319abbdb`. Result: blocked.

| Finding | Decision |
| --- | --- |
| High: a late subscription count can still let a second address receive a plan | Accepted, in [ADR 0002](../decisions/0002-state-and-bootstrap.md#consequences). The text above was corrected. |
| Medium: one failed request could end the audit check | Corrected. The check tries again until its deadline, and each request has a time limit. |
| High: the recovery steps could not release a lock before the first state existed | Corrected, and tested for both stacks with and without a state |
| Medium: the recovery steps left out a release record that was created halfway | Corrected. They now cover every resource. |
| Medium: some statements on alerts, drift and approval were wrong for the first release | Corrected |

A short check, with the fingerprint `1cff7b7f4819aa112707158865d0f355da267ac80880057bb08f2a469ea3d616`, found the pipeline and recovery corrections resolved, and three wrong statements in the documents. Result: blocked.

| Finding | Correction |
| --- | --- |
| The guide said that the pipeline cannot delete a resource. The audit role can remove some settings of the log bucket. | Corrected in the guide, the architecture and ADR 0002 |
| The recovery table said that re-running failed jobs always uses the old plan | Limited to a failed apply job |
| The security guide promised an alert for the first use of the audit role | Corrected |

Codex then reviewed `dde4768e0776d8164e18ecc7756a85a6fce8703c` and found no remaining blockers. The Owner approved that revision, and [pull request #20](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/20) was merged as `c5ace8036d74dc8ba53fe956f19f2afb2a0d815f`.

### Limits of the bootstrap evidence

- The denied-access checks are simulated. No job from another branch has tried to use a role.
- The first use of the roles with a real token is recorded under the [first release](#first-release-evidence).

## First release evidence

The Owner approved `c5ace8036d74dc8ba53fe956f19f2afb2a0d815f` as the release candidate. All 8 checks passed, and [pull request #21](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/21) was merged into `main` as `1c4263e8d01567b276fbe4136e45ec32d7d3356d` with the same files. The Owner published [`v0.1.0`](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/releases/tag/v0.1.0) from that commit on 2026-12-27. Account details stay in the Owner's private record.

The [release run](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/52132909814) has four attempts, all on 2026-12-27. During the last three, the release record carried a test tag that the Owner had added by hand, so that `platform` had a change to plan.

| Attempt | Purpose | Plan code | Result |
| --- | --- | --- | --- |
| [1](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/52132909814/attempts/1) | First deployment | `audit` `40b50058-1`, `platform` `1ae5504d-1` | **Passed.** Both plans were approved, applied and verified. |
| [2](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/52132909814/attempts/2) | Rejection | `platform` `b8dadcae-2` | **Stopped as expected.** The Owner rejected the plan. The apply job did not run, and the tag was still there afterwards. |
| [3](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/52132909814/attempts/3) | Failure | `platform` `ac940f6f-3` | **Failed as expected.** The Owner deleted the stored plan before approving it. The apply job could not download it and stopped before Terraform started. The tag was still there afterwards. |
| [4](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/52132909814/attempts/4) | Recovery | `platform` `ec9d5138-4` | **Passed.** A re-run of all jobs made a new plan. After the approval it removed the tag, and the check found no difference. |

| Check | Result |
| --- | --- |
| Sign-in through OIDC | The plan, audit and deploy roles accepted the tokens of their environments, which confirms the subject in the trust policies |
| Plan digest | The apply job compared the digest of the stored plan with the approved one in attempts 1 and 4 |
| Review of the `audit` plan | The Owner read the stored plan before the approval. It created 21 resources and changed or deleted none. |
| Log delivery and alert address | Passed in the audit check, after the Owner confirmed the address |
| Alert test before the approval of `platform` | Passed. Creating and deleting an empty IAM group caused one alert each. |
| Messages | The Owner received the `platform` plans, with the same code as the waiting job, and the result of every attempt |
| No plan message for the first `audit` plan | As expected, because the alert topic did not exist yet. The run showed a warning. |

The drift check ran three times on 2026-12-27, started by hand:

| Run | State of AWS | Result |
| --- | --- | --- |
| [First](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/52139633696) | After the first deployment | **Passed.** No drift in either stack. |
| [Second](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/52140879636) | With a test tag on the release record | **Failed as expected.** It reported drift in `platform` only, and the Owner received the message. |
| [Third](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/actions/runs/52141474646) | After the tag was removed | **Passed.** No drift in either stack. |

After the release, [pull request #22](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/22) brought the merge commit of `main` back into `dev` as `36f9da193802a094ad1ad3a8614cadafaab39298`, without file changes.

### Limits of the first release evidence

- Done by hand by Chathuranga Sudusinghe, with private evidence: reading the stored `audit` plan, confirming the alert address, deleting the stored plan, the alert test, the messages and the state of the test tag. Public in the linked runs: the job results, the plan codes and counts, and the failed download.
- The rejection, the failure, the recovery and the test drift used `platform` only. For `audit`, only the successful path was used.
- `v0.1.0` did not change the version in an existing release record. It created the record, and attempt 4 only removed the tag. For `v1.0.0`, the expected result is no change in `audit` and one update of this record in `platform`.
- The failure was caused before Terraform started. A failure during `apply` has not happened, so releasing an abandoned lock and keeping a resource that was created halfway are tested offline only.
- No scheduled drift check has been observed. The first one was due on 2026-12-28 at 01:17 UTC and had not started when this record was updated. GitHub [can delay or drop](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule) scheduled runs.
- No budget notification has been received. Chathuranga Sudusinghe set up the budget alerts and checked their address in the AWS console. The evidence is private. Causing a notification only for a test was decided against on 2026-12-27.
- A return to an earlier version is not tested, because `v0.1.0` is the first one.

Codex reviewed this record and the related status updates, with the fingerprint `491407b195c2bceab30acdb1c5d309bbb5e3f2ac4c4db3ca7f8171620d7dab0e`. Result: changes required. Three statements in the root README were wrong: the drift check as running daily, the policy simulator as a test of requests from another branch, and unrestricted permissions for the state bucket. They and four suggestions on wording were corrected. Codex could not open the GitHub pages, so it did not verify the linked runs. A short check, with the fingerprint `db92aa00f6f487961cd32153f86027af4a1285cfa626c204339f09e899ae2e78`, found two sentences that were still too broad, on the Owner's access to the state bucket and on tested repository settings. Both were corrected.

The place for the result of the `v1.0.0` deployment is [Issue #13](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/issues/13), so that the files do not change after the release.
