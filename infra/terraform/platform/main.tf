# Copyright 2026 Chathuranga Sudusinghe
# SPDX-License-Identifier: Apache-2.0

# Deployed release. The daily drift check reads it to find the code to compare
# with AWS. The version is public, so insecure_value keeps it readable in the plan.
resource "aws_ssm_parameter" "release" {
  name           = "/vora/${var.project}/release"
  description    = "Release of VORA Platform Infrastructure that is deployed in this account."
  type           = "String"
  tier           = "Standard"
  insecure_value = var.release
}

locals {
  common_tags = {
    project     = "vora-${var.project}"
    environment = var.environment
    managed_by  = "terraform"
    scope       = "platform"
  }
}
