# Copyright 2026 Chathuranga Sudusinghe
# SPDX-License-Identifier: Apache-2.0

# All IDs are synthetic. The mock provider makes no AWS calls.
mock_provider "aws" {}

variables {
  aws_account_id = "123456789012"
  release        = "v1.2.3"
}

run "release_record" {
  command = plan

  assert {
    condition = (
      aws_ssm_parameter.release.name == "/vora/platform/release" &&
      aws_ssm_parameter.release.type == "String" &&
      aws_ssm_parameter.release.tier == "Standard" &&
      aws_ssm_parameter.release.insecure_value == "v1.2.3"
    )
    error_message = "The release record must be one standard String parameter with the exact name and release."
  }
}

run "rejects_prerelease" {
  command = plan

  variables {
    release = "v1.2.3-rc.1"
  }

  expect_failures = [var.release]
}

run "rejects_version_without_prefix" {
  command = plan

  variables {
    release = "1.2.3"
  }

  expect_failures = [var.release]
}

run "rejects_leading_zero" {
  command = plan

  variables {
    release = "v1.02.3"
  }

  expect_failures = [var.release]
}

run "rejects_invalid_account" {
  command = plan

  variables {
    aws_account_id = "12345"
  }

  expect_failures = [var.aws_account_id]
}
