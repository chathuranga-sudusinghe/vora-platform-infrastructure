# Bootstrap

Creates the storage that Terraform needs before other stacks can run. OIDC and pipeline roles will be added under [ADR 0002](../../../docs/decisions/0002-state-and-bootstrap.md) and [ADR 0004](../../../docs/decisions/0004-identity-and-secrets.md).

> **Do not initialize, plan or apply this code.** It still contains values from the retired AWS account, and its active S3 backend prevents a fresh bootstrap. Phase 1 of the [implementation plan](../../../docs/architecture.md#implementation-phases) corrects both.

## Existing controls

The current code defines one S3 bucket with:

- versioning and S3-managed encryption
- all public access blocks and bucket-owner enforcement
- a policy that denies requests without TLS
- `force_destroy = false` and `prevent_destroy`

Mock tests check these settings. They do not prove that any resource exists.

## Planned bootstrap procedure

The repository owner performs these steps in the AWS bootstrap phase, after the code is corrected and reviewed:

1. Confirm the new account, region, budget alert and temporary administrator access.
2. Create and review a plan using fresh local state. Use no file from the retired account.
3. Apply the reviewed plan and verify each control.
4. Move the new local state to the new bucket under `platform/shared/bootstrap/terraform.tfstate`.
5. Confirm a follow-up plan shows no changes, test a state restore, then delete the local copies.

Exact commands will be added and tested in that phase.
