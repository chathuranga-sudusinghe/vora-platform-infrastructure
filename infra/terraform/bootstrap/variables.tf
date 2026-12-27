# Copyright 2026 Chathuranga Sudusinghe
# SPDX-License-Identifier: Apache-2.0

variable "aws_account_id" {
  description = "12-digit ID of the approved AWS account. It has no default, so the target account is always an explicit choice."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[0-9]{12}$", var.aws_account_id))
    error_message = "aws_account_id must contain exactly 12 digits. Quote it so that leading zeros are kept."
  }
}

variable "aws_region" {
  description = "Region of the state bucket. It must be in the standard AWS partition and support account regional namespaces."
  type        = string
  default     = "ap-south-1"
  nullable    = false

  # This checks the format only. AWS decides whether the Region exists and is
  # enabled for the account.
  validation {
    condition     = can(regex("^[a-z]{2}-[a-z]+-[0-9]$", var.aws_region)) && !startswith(var.aws_region, "cn-")
    error_message = "aws_region must be a Region code in the standard AWS partition, such as ap-south-1."
  }

  validation {
    condition     = !contains(["me-central-1", "me-south-1"], var.aws_region)
    error_message = "aws_region must support S3 account regional namespaces. me-central-1 and me-south-1 do not."
  }
}

variable "project" {
  description = "Project segment of the bootstrap state key."
  type        = string
  default     = "platform"
  nullable    = false

  validation {
    condition     = can(regex("^[a-z0-9]+(-[a-z0-9]+)*$", var.project)) && length(var.project) <= 32
    error_message = "project must be 1 to 32 lowercase letters, digits or single hyphens, and start and end with a letter or digit."
  }
}

variable "environment" {
  description = "Environment segment of the bootstrap state key. Use shared for resources that serve every environment in the account."
  type        = string
  default     = "shared"
  nullable    = false

  validation {
    condition     = can(regex("^[a-z0-9]+(-[a-z0-9]+)*$", var.environment)) && length(var.environment) <= 32
    error_message = "environment must be 1 to 32 lowercase letters, digits or single hyphens, and start and end with a letter or digit."
  }
}

variable "state_bucket_prefix" {
  description = "Start of the state bucket name. The account ID, Region and namespace suffix are added to it."
  type        = string
  default     = "vora-terraform-state"
  nullable    = false

  validation {
    condition     = can(regex("^[a-z0-9]+(-[a-z0-9]+)*$", var.state_bucket_prefix))
    error_message = "state_bucket_prefix must contain only lowercase letters, digits or single hyphens, and start and end with a letter or digit."
  }

  # Compare with the hyphen that the bucket name adds, so that "sthree" and
  # "amzn-s3-demo" are rejected as well as longer reserved values.
  validation {
    condition = alltrue([
      for reserved in ["sthree-", "amzn-s3-demo-"] : !startswith("${var.state_bucket_prefix}-", reserved)
    ])
    error_message = "state_bucket_prefix must not produce a bucket name that starts with sthree- or amzn-s3-demo-, which Amazon S3 reserves."
  }

  # The suffix is "-<12-digit account ID>-<region>-an".
  validation {
    condition     = var.state_bucket_prefix != "vora-audit-logs"
    error_message = "state_bucket_prefix must not be vora-audit-logs, which the audit stack uses."
  }

  validation {
    condition     = length(var.state_bucket_prefix) + 17 + length(var.aws_region) <= 63
    error_message = "state_bucket_prefix is too long. The complete bucket name must not exceed 63 characters."
  }
}

variable "plan_bucket_prefix" {
  description = "Start of the bucket name for saved plans. The account ID, Region and namespace suffix are added to it."
  type        = string
  default     = "vora-terraform-plans"
  nullable    = false

  validation {
    condition     = can(regex("^[a-z0-9]+(-[a-z0-9]+)*$", var.plan_bucket_prefix))
    error_message = "plan_bucket_prefix must contain only lowercase letters, digits or single hyphens, and start and end with a letter or digit."
  }

  validation {
    condition = alltrue([
      for reserved in ["sthree-", "amzn-s3-demo-"] : !startswith("${var.plan_bucket_prefix}-", reserved)
    ])
    error_message = "plan_bucket_prefix must not produce a bucket name that starts with sthree- or amzn-s3-demo-, which Amazon S3 reserves."
  }

  validation {
    condition     = var.plan_bucket_prefix != "vora-audit-logs"
    error_message = "plan_bucket_prefix must not be vora-audit-logs, which the audit stack uses."
  }

  validation {
    condition     = length(var.plan_bucket_prefix) + 17 + length(var.aws_region) <= 63
    error_message = "plan_bucket_prefix is too long. The complete bucket name must not exceed 63 characters."
  }

  validation {
    condition     = var.plan_bucket_prefix != var.state_bucket_prefix
    error_message = "plan_bucket_prefix must differ from state_bucket_prefix, because plans and state use separate buckets."
  }
}

variable "plan_retention_days" {
  description = "Days until a saved plan expires."
  type        = number
  default     = 7
  nullable    = false

  validation {
    condition     = var.plan_retention_days >= 1 && var.plan_retention_days <= 30 && floor(var.plan_retention_days) == var.plan_retention_days
    error_message = "plan_retention_days must be a whole number from 1 to 30."
  }
}

variable "github_repository" {
  description = "Repository whose GitHub environments may use the pipeline roles, with its immutable owner and repository IDs. Without it, no OIDC provider or pipeline role is created."
  type = object({
    owner         = string
    owner_id      = string
    name          = string
    repository_id = string
  })
  default = null

  # These formats also keep wildcards and separators out of the trust policy.
  validation {
    condition = var.github_repository == null ? true : (
      can(regex("^[A-Za-z0-9]+(-[A-Za-z0-9]+)*$", var.github_repository.owner)) &&
      can(regex("^[A-Za-z0-9._-]+$", var.github_repository.name))
    )
    error_message = "github_repository needs the owner and repository names without wildcards, slashes or spaces."
  }

  validation {
    condition = var.github_repository == null ? true : (
      can(regex("^[1-9][0-9]*$", var.github_repository.owner_id)) &&
      can(regex("^[1-9][0-9]*$", var.github_repository.repository_id))
    )
    error_message = "github_repository needs the numeric owner_id and repository_id. Quote them."
  }
}
