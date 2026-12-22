# Terraform

Terraform code for shared platform infrastructure. The [architecture](../../docs/architecture.md) defines boundaries, state layout and delivery.

| Path | Purpose | Status |
| --- | --- | --- |
| [`bootstrap/`](bootstrap/README.md) | State storage, then OIDC and pipeline roles | State storage implemented and tested offline. Not deployed. |
| `platform/` | Audit, alerts and budgets | Planned |

## Rules

- Pass account, region and environment as inputs. Do not add fixed account values.
- Never commit state, plans, `*.tfvars` or `*.tfbackend` files.
- Only the repository owner runs `bootstrap`. Other stacks deploy through the approved pipeline.
- Projects keep their workloads and roles in their own repositories.
- Start new Terraform source files with the copyright and `SPDX-License-Identifier: Apache-2.0` lines used in `bootstrap/`.

## Remote state

Every stack uses the bucket created by `bootstrap` and its own key:

```text
<project>/<environment>/<stack>/terraform.tfstate
```

To configure a stack once the bucket exists:

1. Add the partial backend block from [`backend.tf.example`](bootstrap/backend.tf.example).
2. Copy [`backend.tfbackend.example`](bootstrap/backend.tfbackend.example) to `backend.tfbackend` in the stack and replace the placeholders. Git ignores the copy.
3. Keep `encrypt`, `use_lockfile` and `allowed_account_ids` set. The last one makes Terraform refuse backend credentials for another account. It does not check who owns the bucket, so confirm the bucket name and [owner](bootstrap/README.md#3-wait-and-check-the-bucket) as well.

These steps are for project and platform stacks. The bootstrap stack keeps its local-first `backend.tf` in the repository and follows its own [backend lifecycle](bootstrap/README.md#backend-lifecycle). In every stack, changing the key later needs a reviewed state migration.

Use the default workspace. Named workspaces store state under a different path and bypass this layout.

## Checks

From the repository root:

```bash
terraform fmt -check -recursive infra/terraform
```

Validation and mock tests run in a [clean clone](../../README.md#local-setup) without AWS credentials. CI will run the same checks when it is added.
