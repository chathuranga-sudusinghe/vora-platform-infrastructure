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

output "terraform_plan_bucket_name" {
  description = "Name of the private bucket for saved plans."
  value       = aws_s3_bucket.terraform_plans.bucket
}

output "pipeline_state_keys" {
  description = "State key of each stack that the pipeline deploys."
  value       = local.pipeline_state_keys
}

output "github_environments" {
  description = "GitHub environment that can use each pipeline role."
  value       = local.github_environments
}

output "pipeline_role_arns" {
  description = "ARN of each pipeline role. Empty until github_repository is set."
  value       = { for role, resource in aws_iam_role.pipeline : role => resource.arn }
}

output "project_secrets_read_policy_arn" {
  description = "ARN of the policy that lets a tagged role read its own project's secrets."
  value       = aws_iam_policy.project_secrets_read.arn
}
