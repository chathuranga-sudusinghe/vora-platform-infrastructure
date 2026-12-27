# Issue #6 evidence: continuous integration

Historical record, moved from the [adoption record](../adoption.md) on 2026-12-27. The text is unchanged except for links and heading levels. "This record" and "this section" refer to the adoption record as it was then. Current status is in the adoption record.

## Issue #6 CI evidence

The checks ran locally on 2026-12-22 and 2026-12-23 on uncommitted changes based on `711dec4aafd3c7b39f6c05e1270ce56ccb176c09`. **No GitHub Actions run has taken place.** Each tool matched the SHA-256 digest pinned in the workflow. The Terraform files still have the fingerprint recorded for [Issue #4](issue-4.md#issue-4-validation-evidence).

This is historical evidence for the workflow with the digest below. [Issue #7](issue-7.md#issue-7-terraform-test-evidence) later changed the Terraform job and the quality gate, and records the [current digests](issue-7.md#issue-7-integrated-implementation). The other jobs did not change.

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

The permanent runbook tests replace the disposable script used for [Issue #4](issue-4.md#issue-4-runbook-evidence) and cover the same areas. That script also passed again, 107 of 107, before it was replaced.
