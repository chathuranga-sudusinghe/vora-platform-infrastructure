# Terraform

Terraform code for shared platform infrastructure. The [architecture](../../docs/architecture.md) defines boundaries, state layout and delivery.

| Path | Purpose | Status |
| --- | --- | --- |
| [`bootstrap/`](bootstrap/README.md) | State storage, then OIDC and pipeline roles | Existing code uses retired values. **Do not initialize, plan or apply it.** |
| `platform/` | Audit, alerts and budgets | Planned |

## Rules

- Pass account, region and environment as inputs. Do not add fixed account values.
- Never commit state, plans, `*.tfvars` or `*.tfbackend` files.
- Only the repository owner runs `bootstrap`. Other stacks deploy through the approved pipeline.
- Projects keep their workloads and roles in their own repositories.

## Checks

From the repository root:

```bash
terraform fmt -check -recursive infra/terraform
```

Validation and mock tests will run in CI from a clean directory without AWS credentials.
