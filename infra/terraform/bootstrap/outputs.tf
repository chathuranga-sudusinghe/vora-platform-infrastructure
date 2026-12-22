# Copyright 2026 Chathuranga Sudusinghe
# SPDX-License-Identifier: Apache-2.0

output "terraform_state_bucket_name" {
  description = "Name of the shared VORA Terraform state bucket."
  value       = aws_s3_bucket.terraform_state.bucket
}

output "terraform_state_bucket_arn" {
  description = "ARN of the shared VORA Terraform state bucket."
  value       = aws_s3_bucket.terraform_state.arn
}

output "terraform_state_region" {
  description = "Region of the shared VORA Terraform state bucket."
  value       = var.aws_region
}

output "bootstrap_state_migration_key" {
  description = "Remote state key for this bootstrap configuration."
  value       = local.bootstrap_state_key
}

output "bootstrap_backend_config" {
  description = "Content of backend.tfbackend for migrating this stack to the state bucket."
  value       = local.bootstrap_backend_config
}
