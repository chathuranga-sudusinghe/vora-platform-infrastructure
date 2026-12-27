# Copyright 2026 Chathuranga Sudusinghe
# SPDX-License-Identifier: Apache-2.0

locals {
  # The bootstrap stack gives the pipeline access to these exact names. Change them
  # in both stacks together.
  name_prefix   = "vora-${var.project}"
  bucket_suffix = "${var.aws_account_id}-${var.aws_region}-an"
  log_bucket    = "vora-audit-logs-${local.bucket_suffix}"
  trail_arn     = "arn:aws:cloudtrail:${var.aws_region}:${var.aws_account_id}:trail/${local.name_prefix}-audit"
  topic_arn     = "arn:aws:sns:${var.aws_region}:${var.aws_account_id}:${local.name_prefix}-alerts"

  common_tags = {
    project     = "vora-${var.project}"
    environment = var.environment
    managed_by  = "terraform"
    scope       = "audit"
  }
}
