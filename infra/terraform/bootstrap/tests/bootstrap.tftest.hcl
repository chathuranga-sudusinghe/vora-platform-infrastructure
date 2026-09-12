mock_provider "aws" {}

run "bootstrap_plan" {
  command = plan

  assert {
    condition     = aws_s3_bucket.terraform_state.bucket == "vora-terraform-state-543828674554"
    error_message = "The bootstrap must use the approved shared state bucket name."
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
    condition     = local.insecure_transport_policy.Statement[0].Condition.Bool["aws:SecureTransport"] == "false"
    error_message = "The bucket policy must deny insecure transport."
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
    condition     = local.bootstrap_state_key == "vora-platform/bootstrap/terraform.tfstate"
    error_message = "The documented migration key must remain platform-scoped."
  }
}

