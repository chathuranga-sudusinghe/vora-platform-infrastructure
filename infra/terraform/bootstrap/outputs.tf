output "terraform_state_bucket_name" {
  description = "Name of the shared Vora Terraform state bucket."
  value       = aws_s3_bucket.terraform_state.id
}

output "terraform_state_bucket_arn" {
  description = "ARN of the shared Vora Terraform state bucket."
  value       = aws_s3_bucket.terraform_state.arn
}

output "bootstrap_state_migration_key" {
  description = "Future remote-state key for this bootstrap configuration."
  value       = local.bootstrap_state_key
}

