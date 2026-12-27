# Copyright 2026 Chathuranga Sudusinghe
# SPDX-License-Identifier: Apache-2.0

variable "aws_account_id" {
  description = "12-digit ID of the approved AWS account."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[0-9]{12}$", var.aws_account_id))
    error_message = "aws_account_id must contain exactly 12 digits. Quote it so that leading zeros are kept."
  }
}

variable "aws_region" {
  description = "Region of this stack."
  type        = string
  default     = "ap-south-1"
  nullable    = false

  validation {
    condition     = can(regex("^[a-z]{2}-[a-z]+-[0-9]$", var.aws_region)) && !startswith(var.aws_region, "cn-")
    error_message = "aws_region must be a Region code in the standard AWS partition, such as ap-south-1."
  }
}

variable "project" {
  description = "Project segment of resource names. It must match the bootstrap stack."
  type        = string
  default     = "platform"
  nullable    = false

  validation {
    condition     = can(regex("^[a-z0-9]+(-[a-z0-9]+)*$", var.project)) && length(var.project) <= 32
    error_message = "project must be 1 to 32 lowercase letters, digits or single hyphens, and start and end with a letter or digit."
  }
}

variable "environment" {
  description = "Environment tag. Use shared for resources that serve every environment in the account."
  type        = string
  default     = "shared"
  nullable    = false

  validation {
    condition     = can(regex("^[a-z0-9]+(-[a-z0-9]+)*$", var.environment)) && length(var.environment) <= 32
    error_message = "environment must be 1 to 32 lowercase letters, digits or single hyphens, and start and end with a letter or digit."
  }
}

variable "alert_email" {
  description = "Address that receives alerts and pipeline messages. It is stored in the private state, never in this repository."
  type        = string
  nullable    = false
  sensitive   = true

  validation {
    condition     = can(regex("^[^@[:space:]]+@[^@[:space:]]+\\.[^@[:space:]]+$", var.alert_email))
    error_message = "alert_email must be one email address."
  }
}

variable "log_retention_days" {
  description = "Days until an audit log file expires."
  type        = number
  default     = 365
  nullable    = false

  validation {
    condition     = var.log_retention_days >= 365 && floor(var.log_retention_days) == var.log_retention_days
    error_message = "log_retention_days must be a whole number of at least 365."
  }
}
