# Issue #4 evidence: Terraform bootstrap

Historical record, moved from the [adoption record](../adoption.md) on 2026-12-27. The text is unchanged except for links and heading levels. "This record" and "this section" refer to the adoption record as it was then. Current status is in the adoption record.

## Issue #4 validation evidence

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

## Issue #4 runbook evidence

This evidence covers the commands in the [bootstrap runbook](../../infra/terraform/bootstrap/README.md), separately from the Terraform fingerprint above. The tests extracted the command blocks from the runbook and ran them on 2026-12-22 with synthetic state files and local stand-ins for `aws` and `terraform`. Nothing contacted AWS.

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
