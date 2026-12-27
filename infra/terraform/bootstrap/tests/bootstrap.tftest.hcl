# Copyright 2026 Chathuranga Sudusinghe
# SPDX-License-Identifier: Apache-2.0

# All account IDs are synthetic. The mock provider needs no credentials and
# makes no AWS calls.
mock_provider "aws" {
  mock_data "aws_caller_identity" {
    defaults = {
      account_id = "123456789012"
    }
  }
}

variables {
  aws_account_id = "123456789012"
}

run "default_configuration" {
  command = plan

  assert {
    condition     = aws_s3_bucket.terraform_state.bucket == "vora-terraform-state-123456789012-ap-south-1-an"
    error_message = "The bucket name must follow <prefix>-<account-id>-<region>-an."
  }

  assert {
    condition     = aws_s3_bucket.terraform_state.bucket_namespace == "account-regional"
    error_message = "The bucket must use the account regional namespace."
  }

  assert {
    condition     = aws_s3_bucket.terraform_state.force_destroy == false
    error_message = "The shared state bucket must not allow force destruction."
  }

  assert {
    condition     = aws_s3_bucket_versioning.terraform_state.versioning_configuration[0].status == "Enabled"
    error_message = "S3 versioning must be enabled."
  }

  assert {
    condition     = one(aws_s3_bucket_server_side_encryption_configuration.terraform_state.rule).apply_server_side_encryption_by_default[0].sse_algorithm == "AES256"
    error_message = "Default encryption must use SSE-S3 AES256."
  }

  assert {
    condition = alltrue([
      aws_s3_bucket_public_access_block.terraform_state.block_public_acls,
      aws_s3_bucket_public_access_block.terraform_state.block_public_policy,
      aws_s3_bucket_public_access_block.terraform_state.ignore_public_acls,
      aws_s3_bucket_public_access_block.terraform_state.restrict_public_buckets,
    ])
    error_message = "All S3 public access protections must be enabled."
  }

  assert {
    condition     = aws_s3_bucket_ownership_controls.terraform_state.rule[0].object_ownership == "BucketOwnerEnforced"
    error_message = "The bucket must enforce bucket-owner ownership."
  }

  assert {
    condition = alltrue([
      for bucket in [
        aws_s3_bucket_versioning.terraform_state.bucket,
        aws_s3_bucket_server_side_encryption_configuration.terraform_state.bucket,
        aws_s3_bucket_public_access_block.terraform_state.bucket,
        aws_s3_bucket_ownership_controls.terraform_state.bucket,
        aws_s3_bucket_policy.deny_insecure_transport.bucket,
      ] : bucket == aws_s3_bucket.terraform_state.bucket
    ])
    error_message = "Every control must apply to the state bucket."
  }

  assert {
    condition = jsondecode(aws_s3_bucket_policy.deny_insecure_transport.policy) == {
      Version = "2012-10-17"
      Statement = [
        {
          Sid       = "DenyInsecureTransport"
          Effect    = "Deny"
          Principal = "*"
          Action    = "s3:*"
          Resource = [
            "arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an",
            "arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an/*",
          ]
          Condition = { Bool = { "aws:SecureTransport" = "false" } }
        },
      ]
    }
    error_message = "The bucket policy must deny every request without TLS to the bucket and its objects."
  }

  assert {
    condition = local.common_tags == {
      project     = "vora-platform"
      environment = "shared"
      managed_by  = "terraform"
      scope       = "terraform-state"
    }
    error_message = "Shared platform tags must match the approved values."
  }

  assert {
    condition     = output.bootstrap_state_migration_key == "platform/shared/bootstrap/terraform.tfstate"
    error_message = "The default state key must match ADR 0002."
  }

  assert {
    condition     = output.bootstrap_backend_config == <<-EOT
      bucket              = "vora-terraform-state-123456789012-ap-south-1-an"
      key                 = "platform/shared/bootstrap/terraform.tfstate"
      region              = "ap-south-1"
      encrypt             = true
      use_lockfile        = true
      allowed_account_ids = ["123456789012"]
    EOT
    error_message = "The backend settings must target the new bucket with encryption, locking and an account check."
  }
}

run "another_account_region_and_project" {
  command = plan

  variables {
    aws_account_id      = "012345678901"
    aws_region          = "eu-west-1"
    project             = "example-project"
    environment         = "staging"
    state_bucket_prefix = "example-state"
  }

  override_data {
    target = data.aws_caller_identity.current
    values = {
      account_id = "012345678901"
    }
  }

  assert {
    condition     = output.terraform_state_bucket_name == "example-state-012345678901-eu-west-1-an"
    error_message = "The bucket name must follow the account, Region and prefix inputs and keep leading zeros."
  }

  assert {
    condition     = output.terraform_state_region == "eu-west-1"
    error_message = "The Region output must follow the input."
  }

  assert {
    condition     = output.bootstrap_state_migration_key == "example-project/staging/bootstrap/terraform.tfstate"
    error_message = "The state key must isolate project and environment."
  }

  assert {
    condition     = local.common_tags.project == "vora-example-project" && local.common_tags.environment == "staging"
    error_message = "Tags must follow the project and environment inputs."
  }
}

run "accepts_longest_bucket_name" {
  command = plan

  variables {
    # 36 + 17 + 10 = 63 characters
    state_bucket_prefix = "a23456789-123456789-123456789-123456"
  }

  assert {
    condition     = length(output.terraform_state_bucket_name) == 63
    error_message = "A bucket name of exactly 63 characters must be accepted."
  }
}

run "accepts_prefix_that_only_resembles_a_reserved_one" {
  command = plan

  variables {
    state_bucket_prefix = "sthreestate"
  }

  assert {
    condition     = output.terraform_state_bucket_name == "sthreestate-123456789012-ap-south-1-an"
    error_message = "A prefix without the reserved hyphenated start must be accepted."
  }
}

run "rejects_credentials_for_another_account" {
  command = plan

  override_data {
    target = data.aws_caller_identity.current
    values = {
      account_id = "210987654321"
    }
  }

  expect_failures = [aws_s3_bucket.terraform_state]
}

run "rejects_account_id_too_short" {
  command = plan

  variables {
    aws_account_id = "12345678901"
  }

  expect_failures = [var.aws_account_id]
}

run "rejects_account_id_with_letters" {
  command = plan

  variables {
    aws_account_id = "12345678901a"
  }

  expect_failures = [var.aws_account_id]
}

run "rejects_empty_account_id" {
  command = plan

  variables {
    aws_account_id = ""
  }

  expect_failures = [var.aws_account_id]
}

run "rejects_malformed_region" {
  command = plan

  variables {
    aws_region = "mumbai"
  }

  expect_failures = [var.aws_region]
}

run "rejects_availability_zone_as_region" {
  command = plan

  variables {
    aws_region = "ap-south-1a"
  }

  expect_failures = [var.aws_region]
}

run "rejects_china_partition_region" {
  command = plan

  variables {
    aws_region = "cn-north-1"
  }

  expect_failures = [var.aws_region]
}

run "rejects_govcloud_partition_region" {
  command = plan

  variables {
    aws_region = "us-gov-west-1"
  }

  expect_failures = [var.aws_region]
}

run "rejects_region_without_account_namespace_me_south_1" {
  command = plan

  variables {
    aws_region = "me-south-1"
  }

  expect_failures = [var.aws_region]
}

run "rejects_region_without_account_namespace_me_central_1" {
  command = plan

  variables {
    aws_region = "me-central-1"
  }

  expect_failures = [var.aws_region]
}

run "rejects_project_with_path_separator" {
  command = plan

  variables {
    project = "platform/other"
  }

  expect_failures = [var.project]
}

run "rejects_project_with_uppercase" {
  command = plan

  variables {
    project = "Platform"
  }

  expect_failures = [var.project]
}

run "rejects_empty_project" {
  command = plan

  variables {
    project = ""
  }

  expect_failures = [var.project]
}

run "rejects_environment_with_parent_path" {
  command = plan

  variables {
    environment = ".."
  }

  expect_failures = [var.environment]
}

run "rejects_environment_too_long" {
  command = plan

  variables {
    environment = "a23456789-123456789-123456789-123"
  }

  expect_failures = [var.environment]
}

run "rejects_bucket_prefix_with_dot" {
  command = plan

  variables {
    state_bucket_prefix = "vora.state"
  }

  expect_failures = [var.state_bucket_prefix]
}

run "rejects_bucket_prefix_with_trailing_hyphen" {
  command = plan

  variables {
    state_bucket_prefix = "vora-state-"
  }

  expect_failures = [var.state_bucket_prefix]
}

run "rejects_reserved_bucket_prefix" {
  command = plan

  variables {
    state_bucket_prefix = "amzn-s3-demo-state"
  }

  expect_failures = [var.state_bucket_prefix]
}

run "rejects_exact_reserved_prefix_sthree" {
  command = plan

  variables {
    state_bucket_prefix = "sthree"
  }

  expect_failures = [var.state_bucket_prefix]
}

run "rejects_exact_reserved_prefix_amzn_s3_demo" {
  command = plan

  variables {
    state_bucket_prefix = "amzn-s3-demo"
  }

  expect_failures = [var.state_bucket_prefix]
}

run "rejects_bucket_name_too_long" {
  command = plan

  variables {
    state_bucket_prefix = "a23456789-123456789-123456789-1234567"
  }

  expect_failures = [var.state_bucket_prefix]
}
