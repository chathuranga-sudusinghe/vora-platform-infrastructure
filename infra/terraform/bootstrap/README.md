# Terraform State Bootstrap

This configuration creates only the shared S3 storage foundation for Vora
Terraform state in AWS account `543828674554` and region `ap-south-1`.

## Initial bootstrap behavior

The bootstrap intentionally has no active remote backend configuration because
the backend bucket does not exist before the first apply. Initial bootstrap state
may be local only temporarily. Do not run `terraform apply` without the required
company review and approval.

After the bucket has been created, a separate, deliberate migration can use:

- bucket: `vora-terraform-state-543828674554`
- key: `vora-platform/bootstrap/terraform.tfstate`
- region: `ap-south-1`

At migration time, copy `backend.tf.example` to `backend.tf`, then initialize with
the reviewed backend settings in `backend.tfbackend.example`. State migration is
outside this bootstrap task.

## Shared-state model

```text
vora-terraform-state-543828674554
├── vora-platform/bootstrap/terraform.tfstate
├── vora-oiap/production/terraform.tfstate
├── vora-edip/production/terraform.tfstate
└── future-project/...
```

Shared storage does not mean shared authorization. Each project repository will
later receive an isolated IAM role with permissions limited to its own state
prefix. This bootstrap does not create OIAP or EDIP roles, application deployment
roles, application runtime resources, or project-specific prefix permissions.

The existing account-level GitHub OIDC provider is shared infrastructure, but it
is only documented here. It is not created, imported, or managed by this
bootstrap.

## Resources and controls

The configuration manages one S3 bucket and its supporting S3 controls:

- versioning enabled;
- default server-side encryption with Amazon S3-managed keys (SSE-S3/AES256);
- all four S3 public-access protections enabled;
- `BucketOwnerEnforced` object ownership;
- a bucket policy denying non-TLS requests;
- `force_destroy = false`; and
- Terraform `prevent_destroy` protection on the bucket.

Provider-level default tags apply this ownership metadata to taggable resources:

```hcl
project     = "vora-platform"
environment = "shared"
managed_by  = "terraform"
scope       = "terraform-state"
```

## Validation

From the repository root:

```bash
terraform fmt -recursive infra/terraform
terraform fmt -check -recursive infra/terraform
cd infra/terraform/bootstrap
terraform init
terraform validate
terraform test
```

With valid AWS credentials, review a saved plan without applying it:

```bash
terraform plan -out=bootstrap.tfplan
terraform show bootstrap.tfplan
```

Saved plan files and Terraform state are ignored by Git and must not be committed.

