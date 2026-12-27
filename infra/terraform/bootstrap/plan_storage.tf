# Copyright 2026 Chathuranga Sudusinghe
# SPDX-License-Identifier: Apache-2.0

# Saved Terraform plans can contain sensitive values, so they stay in this
# private bucket for a short time and are never workflow artifacts.

resource "aws_s3_bucket" "terraform_plans" {
  bucket           = local.terraform_plan_bucket
  bucket_namespace = "account-regional"
  force_destroy    = false
}

resource "aws_s3_bucket_versioning" "terraform_plans" {
  bucket = aws_s3_bucket.terraform_plans.bucket

  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "terraform_plans" {
  bucket = aws_s3_bucket.terraform_plans.bucket

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_s3_bucket_public_access_block" "terraform_plans" {
  bucket = aws_s3_bucket.terraform_plans.bucket

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_ownership_controls" "terraform_plans" {
  bucket = aws_s3_bucket.terraform_plans.bucket

  rule {
    object_ownership = "BucketOwnerEnforced"
  }
}

resource "aws_s3_bucket_policy" "terraform_plans" {
  bucket = aws_s3_bucket.terraform_plans.bucket
  policy = jsonencode(local.plan_bucket_policy)

  depends_on = [aws_s3_bucket_public_access_block.terraform_plans]
}

resource "aws_s3_bucket_lifecycle_configuration" "terraform_plans" {
  bucket = aws_s3_bucket.terraform_plans.bucket

  rule {
    id     = "expire-plans"
    status = "Enabled"

    filter {
      prefix = "" # every object
    }

    expiration {
      days = var.plan_retention_days
    }

    noncurrent_version_expiration {
      noncurrent_days = 1
    }

    abort_incomplete_multipart_upload {
      days_after_initiation = 1
    }
  }

  # S3 does not allow this setting in a rule that also expires objects by age.
  rule {
    id     = "remove-expired-delete-markers"
    status = "Enabled"

    filter {
      prefix = "" # every object
    }

    expiration {
      expired_object_delete_marker = true
    }
  }

  depends_on = [aws_s3_bucket_versioning.terraform_plans]
}
