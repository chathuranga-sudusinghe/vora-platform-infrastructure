# Copy this file to backend.tf only after the shared state bucket exists and a
# deliberate migration is approved. Do not commit a populated backend.tf if it
# contains environment-specific settings.
terraform {
  backend "s3" {}
}

