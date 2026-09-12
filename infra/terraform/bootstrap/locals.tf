locals {
  aws_account_id = "543828674554"
  aws_region     = "ap-south-1"

  terraform_state_bucket = "vora-terraform-state-543828674554"
  bootstrap_state_key    = "vora-platform/bootstrap/terraform.tfstate"

  insecure_transport_policy = {
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "DenyInsecureTransport"
        Effect    = "Deny"
        Principal = "*"
        Action    = "s3:*"
        Resource = [
          "arn:aws:s3:::${local.terraform_state_bucket}",
          "arn:aws:s3:::${local.terraform_state_bucket}/*",
        ]
        Condition = {
          Bool = {
            "aws:SecureTransport" = "false"
          }
        }
      },
    ]
  }

  common_tags = {
    project     = "vora-platform"
    environment = "shared"
    managed_by  = "terraform"
    scope       = "terraform-state"
  }
}

