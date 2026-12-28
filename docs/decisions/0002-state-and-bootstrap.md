# 0002: State storage and bootstrap

**Status:** Accepted, 2026-12-22. Changed on 2026-12-27 to a separate audit stack, with [pull request #17](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/17).

## Context

State can contain [sensitive data](https://developer.hashicorp.com/terraform/language/manage-sensitive-data) and controls real infrastructure. The storage and roles must exist before the pipeline can use them.

## Decision

- Use one S3 state bucket per account with [versioning, encryption, public access blocks, TLS-only access](https://docs.aws.amazon.com/AmazonS3/latest/userguide/security-best-practices.html) and deletion protection.
- Create it in the [account regional namespace](https://docs.aws.amazon.com/AmazonS3/latest/userguide/gpbucketnamespaces.html), so no other account can claim the name.
- Use S3 native locking. DynamoDB locking is [deprecated](https://developer.hashicorp.com/terraform/language/backend/s3).
- Use `<project>/<environment>/<stack>/terraform.tfstate` and restrict each role to its prefix.
- Start with S3-managed encryption keys. Add customer-managed keys when separate key control is justified.
- Store saved plans in a separate private bucket with short retention.
- Keep the audit trail, its bucket and all alerts in their own `audit` stack. GitHub Actions deploys it with a separate role and a separate approval. The role that deploys `platform` has no access to it, so it cannot change the controls that watch it.
- Work in this order: pipeline roles, `audit`, a check that log files arrive, then `platform`. The release workflow enforces the last three. This replaces the plan of 2026-12-27 to keep auditing in `bootstrap`, which needed the trail before the roles that now deploy it.
- Keep audit logs for one year. CloudTrail [delivers one copy of management events](https://aws.amazon.com/cloudtrail/pricing/) without charge. Storage in S3 is billed.
- Forward alerts from other Regions to one topic in the home Region. IAM events arrive in `us-east-1`, and [root sign-ins](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-aws-console-sign-in-events.html) in `us-east-1`, `us-east-2` or `us-west-2`.
- The repository owner applies `bootstrap` with temporary credentials. Its new local state moves to the new bucket and the local copy is deleted after verification.

## Implementation status

Acceptance covers the design. It is not evidence that a control works in AWS.

| Part | Status on 2026-12-27 |
| --- | --- |
| State bucket, its protections, account checks, S3 locking settings and state key layout | Implemented as code and tested offline with a mock provider under [Issue #4](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/issues/4) |
| Bucket creation and control checks in AWS | Done, see the [evidence](../evidence/issue-13.md#aws-bootstrap-evidence) |
| Move of the new local state to S3 | Done with the [procedure](../../infra/terraform/bootstrap/README.md#bootstrap-procedure), see the [evidence](../evidence/issue-13.md#aws-bootstrap-evidence) |
| IAM roles restricted to their state prefix | Deployed for the `audit` and `platform` stacks, with simulated access checks, see the [evidence](../evidence/issue-13.md#aws-bootstrap-evidence). The jobs of [`v0.1.0`](../evidence/issue-13.md#first-release-evidence) used them. The roles can also list object names in the whole bucket, because the first plan [needs it](../../infra/terraform/bootstrap/README.md#github-access). Project roles belong to each project. |
| Private bucket for saved plans | Deployed, and used by [`v0.1.0`](../evidence/issue-13.md#first-release-evidence) |
| Audit trail, its bucket and alerts | Implemented as code in [`audit/`](../../infra/terraform/audit/), and deployed with [`v0.1.0`](../evidence/issue-13.md#first-release-evidence), 2026-12-27 |
| State restore test | Passed in an isolated state key, see the [evidence](../evidence/issue-13.md#aws-bootstrap-evidence) |

## Consequences

- The pipeline cannot change its own identity or the state bucket.
- The audit role can weaken auditing: it could redirect the trail, turn off an alert rule, shorten retention, change the log bucket or topic policy, or remove some settings of the log bucket, such as its public access block. It has no permission to stop the trail, or to delete log files, the topic or an alert rule. It could also subscribe another address. Its protection is the separate approval of each audit plan, an alert when the role is used, and a check for a second subscription. The first deployment has no such alert, because it creates the trail and the topic. The number of subscriptions can be late, so a second address could still receive a plan in a short window. This risk is accepted since 2026-12-27, because it keeps plans in the messages. The plan text in a message contains no secret value, but it shows the account ID and resource names. After the [release review](../evidence/issue-13.md#release-review) of 2026-12-27 this decision was kept.
- The alert address is stored in the private state and the saved plan file of the `audit` stack. The plan text hides it, because the input is marked as sensitive.
- Bootstrap changes stay manual, infrequent and closely reviewed.
- A state restore test is required before other stacks use the bucket.

## Alternatives

One bucket per project isolates more but adds management work. It remains an option for a project with stricter needs. HCP Terraform would add another service and access boundary.
