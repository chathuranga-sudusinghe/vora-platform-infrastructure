# Issue #13 evidence: pipeline identity and plan storage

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
| Terraform 1.11.0 | Not run locally. CI runs it. |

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

Codex reviewed the first version before the commit, on 2026-12-27. The content had the fingerprint `13b4a55f2499b54ff5fa5542988f4e72dc7ba408a446281f6894da83cddd9966`, which is the SHA-256 of the sorted SHA-256 list of all changed files. Result: changes required, with three High, four Medium and one Low finding. The Owner approved correcting all of them.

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

Codex reviewed the corrected version on the same day, with the fingerprint `d3b8df383c658cf19d01c0c692177681644461a88e4acdde46f82ee192f24273`. Seven findings were resolved. The session tag finding stays partly open until a role that reads secrets exists. Result: changes required, with two new Medium findings. The Owner approved both corrections.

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

Suggestions to reduce duplication and shorten the documents are left for a later change. The review of the final version is pending and belongs in the pull request.

For the release pipeline, Codex also suggested binding approval to the exact plan object version and its digest. This is open.

### Limits

- Mock tests do not show how AWS evaluates the policies. The [denied-access checks](../../infra/terraform/bootstrap/README.md#github-access) in the new account are pending.
- The deploy role's permissions were written before the `platform` stack exists. They may need changes when that stack is planned.
- The OIDC subject has not been compared with a real token.
