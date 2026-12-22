# 0002: State storage and bootstrap

**Status:** Proposed

## Context

State can contain sensitive data and controls real infrastructure. The storage and roles must exist before the pipeline can use them.

## Decision

- Use one S3 state bucket per account with versioning, encryption, public access blocks, TLS-only access and deletion protection.
- Create it in the [account regional namespace](https://docs.aws.amazon.com/AmazonS3/latest/userguide/gpbucketnamespaces.html), so no other account can claim the name.
- Use S3 native locking. DynamoDB locking is [deprecated](https://developer.hashicorp.com/terraform/language/backend/s3).
- Use `<project>/<environment>/<stack>/terraform.tfstate` and restrict each role to its prefix.
- Start with S3-managed encryption keys. Add customer-managed keys when separate key control is justified.
- Store saved plans in a separate private bucket with short retention.
- The repository owner applies `bootstrap` with temporary credentials. Its new local state moves to the new bucket and the local copy is deleted after verification.

## Consequences

- The pipeline cannot change its own identity or state controls.
- Bootstrap changes stay manual, infrequent and closely reviewed.
- A state restore test is required before other stacks use the bucket.

## Alternatives

One bucket per project isolates more but adds management work. It remains an option for a project with stricter needs. HCP Terraform would add another service and access boundary.
