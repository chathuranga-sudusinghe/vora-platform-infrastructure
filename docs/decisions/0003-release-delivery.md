# 0003: Release delivery and approval

**Status:** Accepted, 2026-12-27, with [pull request #17](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/pull/17). The [implementation status](#implementation-status) shows what exists today.

## Context

Deployment should be automatic but must not change AWS without an informed human decision. Workflow output becomes public with the repository.

## Decision

- Pull requests run offline checks only.
- A published stable release on `main` starts deployment. A person publishes it, because [events created with the workflow's `GITHUB_TOKEN`](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) do not start release workflows.
- One [workflow](../../.github/workflows/release.yml) deploys `audit` first, checks that log files arrive, and then deploys `platform`. Each stack has its own approval. A stack without changes needs none.
- The plan job saves the plan to private storage and publishes only its status, code, digest, storage key, object versions and resource counts. The output of every command stays in the plan bucket.
- The full plan goes to the Owner in a private message, so approval of a `platform` plan normally needs no search in AWS. The Owner reads every `audit` plan in the plan bucket. The message and the [name of the waiting job](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts) show the same plan code, which is the start of the digest and the number of the attempt. The code changes whenever the plan is created again, and stays the same when a partial re-run uses the same plan. If the message with the right code is missing, the summary of the plan job names the stored plan. A message over about 100 KB is replaced by a short one that names the place of the plan.
- Two [GitHub environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments), `platform-audit` and `platform-deploy`, require approval. [Administrator bypass](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/review-deployments) is disabled.
- The apply job downloads one exact [object version](https://docs.aws.amazon.com/AmazonS3/latest/userguide/versioning-workflows.html) of the plan and compares its SHA-256 digest with the one shown before the approval. It then applies that file, [one deployment at a time](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency).
- Verification follows every deployment. A new plan must show no changes. For `audit`, the trail must deliver logs and the Owner's own subscription must be confirmed. For `platform`, the release record must show the release.
- Private messages tell the Owner that a plan waits, and whether the release succeeded or failed. A release that fails the first check gets no AWS credentials, so only GitHub shows that failure. Failure does not trigger automatic destruction or rollback, because Terraform [has no rollback](https://developer.hashicorp.com/terraform/tutorials/cli/apply) and an automatic one would be a change that nobody has read. The Owner [fixes forward or returns to an earlier version](../../infra/terraform/bootstrap/README.md#return-to-an-earlier-version) with a new plan.
- The pipeline repeats failed requests of the audit check until a deadline. It has no fallback to another way of deploying, because [a path that is rarely used](https://aws.amazon.com/builders-library/avoiding-fallback-in-distributed-systems/) is likely to fail when it is needed.

## Implementation status

| Part | Status on 2026-12-27 |
| --- | --- |
| Workflow, [commands](../../infra/terraform/pipeline.py) and both stacks | Deployed with [`v0.1.0`](../evidence/issue-13.md#first-release-evidence), after [offline tests](../evidence/issue-13.md#release-pipeline-validation-evidence), under [Issue #13](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/issues/13) |
| GitHub environments with required reviewers | Created and read back, see the [evidence](../evidence/issue-13.md#aws-bootstrap-evidence). Used for approvals and a rejection. |
| Rejected, failed and successful runs in AWS | Done, see the [evidence](../evidence/issue-13.md#first-release-evidence) |

## Consequences

- Publishing a release and approving its plans are separate decisions.
- The version ID and digest pass from the plan job to the apply job as job outputs, so they appear in public logs. They give no access to the plan.
- A matching code does not prove that a message is genuine, because the code is public. Whoever can publish to the alert topic could send another text. This risk is accepted for `platform` plans since 2026-12-27.
- The audit trail is checked before the `platform` plan, not again after the approval. This risk is accepted since 2026-12-27, while `platform` holds only the release record. Reassess it before the first service is added.
- Plans expire in the plan bucket after [seven days](../../infra/terraform/bootstrap/README.md#inputs) by default, but S3 removes them [later](https://docs.aws.amazon.com/AmazonS3/latest/userguide/lifecycle-expire-general-considerations.html). This is cleanup and not a deadline for approval. Terraform refuses a plan when the state has changed since it was made.
- While one release waits, GitHub keeps only the last run that joined the queue. Each run deploys the commit of its own tag, so the Owner checks that the run that was kept has the wanted changes. A re-run of an older release can replace a newer one that waits. GitHub offers a [longer queue](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency), but the current workflow linter rejects that setting.
- With one maintainer, the same person may make both. The release candidate is reviewed first under the [review policy](../adoption.md#review-policy), and self-review prevention stays off until a second approver exists.
- The approval gate needs a public repository on the current plan types, so deployment waits for publication.

## Alternatives

Applying on merge gives no approval of the final plan. Uploading plans as workflow artifacts could disclose [sensitive data](https://developer.hashicorp.com/terraform/cli/commands/plan). A manual-only process does not meet the automation goal.
