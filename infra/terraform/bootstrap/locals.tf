# Copyright 2026 Chathuranga Sudusinghe
# SPDX-License-Identifier: Apache-2.0

locals {
  stack = "bootstrap"

  # Amazon S3 requires this format for the account regional namespace.
  terraform_state_bucket = "${var.state_bucket_prefix}-${var.aws_account_id}-${var.aws_region}-an"

  terraform_plan_bucket = "${var.plan_bucket_prefix}-${var.aws_account_id}-${var.aws_region}-an"

  # Created by the audit stack, which uses the same name.
  audit_log_bucket = "vora-audit-logs-${var.aws_account_id}-${var.aws_region}-an"

  # Start of IAM, trail, rule and topic names.
  name_prefix = "vora-${var.project}"

  # Every stack uses <project>/<environment>/<stack>/terraform.tfstate.
  bootstrap_state_key = "${var.project}/${var.environment}/${local.stack}/terraform.tfstate"

  # Settings for backend.tfbackend. They contain no credentials.
  bootstrap_backend_config = <<-EOT
    bucket              = "${local.terraform_state_bucket}"
    key                 = "${local.bootstrap_state_key}"
    region              = "${var.aws_region}"
    encrypt             = true
    use_lockfile        = true
    allowed_account_ids = ["${var.aws_account_id}"]
  EOT

  insecure_transport_policy = {
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "DenyInsecureTransport"
        Effect    = "Deny"
        Principal = "*"
        Action    = "s3:*"
        Resource = [
          "arn:aws:s3:::${local.terraform_state_bucket}",
          "arn:aws:s3:::${local.terraform_state_bucket}/*",
        ]
        Condition = {
          Bool = {
            "aws:SecureTransport" = "false"
          }
        }
      },
    ]
  }

  plan_bucket_policy = {
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "DenyInsecureTransport"
        Effect    = "Deny"
        Principal = "*"
        Action    = "s3:*"
        Resource = [
          "arn:aws:s3:::${local.terraform_plan_bucket}",
          "arn:aws:s3:::${local.terraform_plan_bucket}/*",
        ]
        Condition = {
          Bool = {
            "aws:SecureTransport" = "false"
          }
        }
      },
    ]
  }

  common_tags = {
    project     = "vora-${var.project}"
    environment = var.environment
    managed_by  = "terraform"
    scope       = "terraform-state"
  }
}
