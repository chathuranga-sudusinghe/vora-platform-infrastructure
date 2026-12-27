# Copyright 2026 Chathuranga Sudusinghe
# SPDX-License-Identifier: Apache-2.0

# All account IDs are synthetic. The mock provider makes no AWS calls.
mock_provider "aws" {
  mock_data "aws_caller_identity" {
    defaults = {
      account_id = "123456789012"
    }
  }

  # Gives unset filter sizes the value 0 during planning, so they can be checked.
  mock_resource "aws_s3_bucket_lifecycle_configuration" {
    override_during = plan
    defaults        = {}
  }
}

variables {
  aws_account_id = "123456789012"
}

run "plan_bucket_is_private" {
  command = plan

  assert {
    condition     = output.terraform_plan_bucket_name == "vora-terraform-plans-123456789012-ap-south-1-an"
    error_message = "The bucket name must follow <prefix>-<account-id>-<region>-an."
  }

  assert {
    condition     = aws_s3_bucket.terraform_plans.bucket_namespace == "account-regional" && aws_s3_bucket.terraform_plans.force_destroy == false
    error_message = "The plan bucket must use the account namespace and refuse force destruction."
  }

  assert {
    condition = alltrue([
      aws_s3_bucket_public_access_block.terraform_plans.block_public_acls,
      aws_s3_bucket_public_access_block.terraform_plans.block_public_policy,
      aws_s3_bucket_public_access_block.terraform_plans.ignore_public_acls,
      aws_s3_bucket_public_access_block.terraform_plans.restrict_public_buckets,
    ])
    error_message = "All S3 public access protections must be enabled."
  }

  assert {
    condition     = one(aws_s3_bucket_server_side_encryption_configuration.terraform_plans.rule).apply_server_side_encryption_by_default[0].sse_algorithm == "AES256"
    error_message = "Saved plans must be encrypted."
  }

  assert {
    condition     = aws_s3_bucket_versioning.terraform_plans.versioning_configuration[0].status == "Enabled"
    error_message = "Versioning must be enabled."
  }

  assert {
    condition     = aws_s3_bucket_ownership_controls.terraform_plans.rule[0].object_ownership == "BucketOwnerEnforced"
    error_message = "The bucket must enforce bucket-owner ownership."
  }

  assert {
    condition = alltrue([
      for bucket in [
        aws_s3_bucket_versioning.terraform_plans.bucket,
        aws_s3_bucket_server_side_encryption_configuration.terraform_plans.bucket,
        aws_s3_bucket_public_access_block.terraform_plans.bucket,
        aws_s3_bucket_ownership_controls.terraform_plans.bucket,
        aws_s3_bucket_policy.terraform_plans.bucket,
        aws_s3_bucket_lifecycle_configuration.terraform_plans.bucket,
      ] : bucket == aws_s3_bucket.terraform_plans.bucket
    ])
    error_message = "Every control must apply to the plan bucket."
  }

  assert {
    condition = jsondecode(aws_s3_bucket_policy.terraform_plans.policy) == {
      Version = "2012-10-17"
      Statement = [
        {
          Sid       = "DenyInsecureTransport"
          Effect    = "Deny"
          Principal = "*"
          Action    = "s3:*"
          Resource = [
            "arn:aws:s3:::vora-terraform-plans-123456789012-ap-south-1-an",
            "arn:aws:s3:::vora-terraform-plans-123456789012-ap-south-1-an/*",
          ]
          Condition = { Bool = { "aws:SecureTransport" = "false" } }
        },
      ]
    }
    error_message = "The bucket policy must deny every request without TLS."
  }
}

run "plans_expire" {
  command = plan

  assert {
    condition = (
      length(aws_s3_bucket_lifecycle_configuration.terraform_plans.rule) == 2 &&
      alltrue([for rule in aws_s3_bucket_lifecycle_configuration.terraform_plans.rule : rule.status == "Enabled"])
    )
    error_message = "Both cleanup rules must be enabled."
  }

  # Any filter value would leave some plans in the bucket.
  assert {
    condition = alltrue([
      for rule in aws_s3_bucket_lifecycle_configuration.terraform_plans.rule :
      length(rule.filter) == 1 && alltrue([
        for filter in rule.filter : (
          filter.prefix == "" &&
          filter.object_size_greater_than == 0 &&
          filter.object_size_less_than == 0 &&
          length(filter.tag) == 0 &&
          length(filter.and) == 0
        )
      ])
    ])
    error_message = "Both cleanup rules must cover every object."
  }

  assert {
    condition = (
      aws_s3_bucket_lifecycle_configuration.terraform_plans.rule[0].expiration[0].days == 7 &&
      aws_s3_bucket_lifecycle_configuration.terraform_plans.rule[0].noncurrent_version_expiration[0].noncurrent_days == 1 &&
      aws_s3_bucket_lifecycle_configuration.terraform_plans.rule[0].noncurrent_version_expiration[0].newer_noncurrent_versions == null &&
      aws_s3_bucket_lifecycle_configuration.terraform_plans.rule[0].abort_incomplete_multipart_upload[0].days_after_initiation == 1 &&
      aws_s3_bucket_lifecycle_configuration.terraform_plans.rule[1].expiration[0].expired_object_delete_marker == true
    )
    error_message = "Plans must expire after seven days, and old versions, unfinished uploads and delete markers must be removed."
  }
}

run "rejects_unlimited_retention" {
  command = plan

  variables {
    plan_retention_days = 0
  }

  expect_failures = [var.plan_retention_days]
}

run "rejects_long_retention" {
  command = plan

  variables {
    plan_retention_days = 31
  }

  expect_failures = [var.plan_retention_days]
}

run "rejects_shared_bucket_for_plans_and_state" {
  command = plan

  variables {
    plan_bucket_prefix = "vora-terraform-state"
  }

  expect_failures = [var.plan_bucket_prefix]
}

run "rejects_reserved_plan_bucket_prefix" {
  command = plan

  variables {
    plan_bucket_prefix = "sthree"
  }

  expect_failures = [var.plan_bucket_prefix]
}

run "rejects_plan_bucket_name_too_long" {
  command = plan

  variables {
    plan_bucket_prefix = "a23456789-123456789-123456789-1234567"
  }

  expect_failures = [var.plan_bucket_prefix]
}
