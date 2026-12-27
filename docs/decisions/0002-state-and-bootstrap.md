# 0002: State storage and bootstrap

**Status:** Accepted, 2026-12-22

## Context

State can contain [sensitive data](https://developer.hashicorp.com/terraform/language/manage-sensitive-data) and controls real infrastructure. The storage and roles must exist before the pipeline can use them.

## Decision

- Use one S3 state bucket per account with [versioning, encryption, public access blocks, TLS-only access](https://docs.aws.amazon.com/AmazonS3/latest/userguide/security-best-practices.html) and deletion protection.
- Create it in the [account regional namespace](https://docs.aws.amazon.com/AmazonS3/latest/userguide/gpbucketnamespaces.html), so no other account can claim the name.
- Use S3 native locking. DynamoDB locking is [deprecated](https://developer.hashicorp.com/terraform/language/backend/s3).
- Use `<project>/<environment>/<stack>/terraform.tfstate` and restrict each role to its prefix.
- Start with S3-managed encryption keys. Add customer-managed keys when separate key control is justified.
- Store saved plans in a separate private bucket with short retention.
- Keep the audit trail, its bucket and all alerts in `bootstrap`, decided on 2026-12-27, so that the pipeline cannot change the controls that watch it. The trail must be delivering logs before the pipeline roles are created.
- The repository owner applies `bootstrap` with temporary credentials. Its new local state moves to the new bucket and the local copy is deleted after verification.

## Implementation status

Acceptance covers the design. It is not evidence that a control works in AWS.

| Part | Status on 2026-12-22 |
| --- | --- |
| State bucket, its protections, account checks, S3 locking settings and state key layout | Implemented as code and tested offline with a mock provider under [Issue #4](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/issues/4) |
| Bucket creation and control checks in AWS | Pending. Nothing is deployed. |
| Move of the new local state to S3 | Pending. Procedure [documented](../../infra/terraform/bootstrap/README.md#bootstrap-procedure), not tested. |
| IAM roles restricted to their state prefix | Implemented as code for the platform stack, 2026-12-27, under [Issue #13](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/issues/13). Not deployed. The roles can also list object names in the whole bucket, because the first plan [needs it](../../infra/terraform/bootstrap/README.md#github-access). Project roles belong to each project. |
| Private bucket for saved plans | Implemented as code, 2026-12-27. Not deployed. |
| Audit trail, its bucket and alerts | Pending. Not implemented. |
| State restore test | Pending |

## Consequences

- The pipeline cannot change its own identity, state, audit or alert controls.
- Bootstrap changes stay manual, infrequent and closely reviewed.
- A state restore test is required before other stacks use the bucket.

## Alternatives

One bucket per project isolates more but adds management work. It remains an option for a project with stricter needs. HCP Terraform would add another service and access boundary.
