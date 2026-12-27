# Copyright 2026 Chathuranga Sudusinghe
# SPDX-License-Identifier: Apache-2.0

# All IDs and names are synthetic. The mock provider makes no AWS calls.
mock_provider "aws" {
  mock_data "aws_caller_identity" {
    defaults = {
      account_id = "123456789012"
    }
  }

  # Known during planning, so that the trust policy can be checked.
  mock_resource "aws_iam_openid_connect_provider" {
    override_during = plan
    defaults = {
      arn = "arn:aws:iam::123456789012:oidc-provider/token.actions.githubusercontent.com"
    }
  }

  mock_resource "aws_iam_policy" {
    override_during = plan
    defaults = {
      arn = "arn:aws:iam::123456789012:policy/mock"
    }
  }
}

variables {
  aws_account_id = "123456789012"
}

run "no_github_access_by_default" {
  command = plan

  assert {
    condition = (
      length(aws_iam_openid_connect_provider.github) == 0 &&
      length(aws_iam_role.pipeline) == 0 &&
      length(aws_iam_role_policy.pipeline) == 0 &&
      length(aws_iam_policy.pipeline_boundary) == 0
    )
    error_message = "Without github_repository, GitHub must have no access."
  }
}

run "github_roles" {
  command = plan

  variables {
    github_repository = {
      owner         = "example-owner"
      owner_id      = "1001"
      name          = "example-repository"
      repository_id = "2002"
    }
  }

  assert {
    condition = (
      aws_iam_openid_connect_provider.github[0].url == "https://token.actions.githubusercontent.com" &&
      aws_iam_openid_connect_provider.github[0].client_id_list == toset(["sts.amazonaws.com"])
    )
    error_message = "The provider must accept only GitHub tokens for AWS STS."
  }

  assert {
    condition     = toset(keys(aws_iam_role.pipeline)) == toset(["plan", "deploy"])
    error_message = "There must be exactly one plan role and one deploy role."
  }

  # Compares the complete policy, so another statement or operator fails.
  assert {
    condition = alltrue([
      for role in ["plan", "deploy"] : jsondecode(aws_iam_role.pipeline[role].assume_role_policy) == {
        Version = "2012-10-17"
        Statement = [
          {
            Sid       = "GitHubEnvironment"
            Effect    = "Allow"
            Principal = { Federated = "arn:aws:iam::123456789012:oidc-provider/token.actions.githubusercontent.com" }
            Action    = "sts:AssumeRoleWithWebIdentity"
            Condition = {
              StringEquals = {
                "token.actions.githubusercontent.com:aud" = "sts.amazonaws.com"
                "token.actions.githubusercontent.com:sub" = "repo:example-owner@1001/example-repository@2002:environment:platform-${role}"
              }
            }
          },
        ]
      }
    ])
    error_message = "Each role must trust only its own environment of the exact repository."
  }

  assert {
    condition = alltrue([
      for role in values(aws_iam_role.pipeline) :
      role.permissions_boundary == aws_iam_policy.pipeline_boundary[0].arn && role.max_session_duration == 3600
    ])
    error_message = "Each role needs the permission boundary and a one-hour limit."
  }

  # Complete policies, so any added action, resource or condition fails.
  assert {
    condition = jsondecode(aws_iam_role_policy.pipeline["plan"].policy) == {
      Version = "2012-10-17"
      Statement = [
        {
          Sid    = "FindState"
          Effect = "Allow"
          Action = [
            "s3:ListBucket",
          ]
          Resource = [
            "arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an",
          ]
        },
        {
          Sid    = "ReadState"
          Effect = "Allow"
          Action = [
            "s3:GetObject",
          ]
          Resource = [
            "arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an/platform/shared/platform/terraform.tfstate",
          ]
        },
        {
          Sid    = "LockState"
          Effect = "Allow"
          Action = [
            "s3:GetObject",
            "s3:PutObject",
            "s3:DeleteObject",
          ]
          Resource = [
            "arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an/platform/shared/platform/terraform.tfstate.tflock",
          ]
        },
        {
          Sid    = "ReadServices"
          Effect = "Allow"
          Action = [
            "ssm:GetParameter",
            "ssm:ListTagsForResource",
          ]
          Resource = [
            "arn:aws:ssm:ap-south-1:123456789012:parameter/vora/platform/release",
          ]
        },
        {
          Sid    = "ListServices"
          Effect = "Allow"
          Action = [
            "ssm:DescribeParameters",
          ]
          Resource = [
            "*",
          ]
        },
        {
          Sid    = "StorePlan"
          Effect = "Allow"
          Action = [
            "s3:PutObject",
          ]
          Resource = [
            "arn:aws:s3:::vora-terraform-plans-123456789012-ap-south-1-an/platform/shared/platform/*",
          ]
        },
      ]
    }
    error_message = "The plan role must only read, hold the state lock and store plans."
  }

  assert {
    condition = jsondecode(aws_iam_role_policy.pipeline["deploy"].policy) == {
      Version = "2012-10-17"
      Statement = [
        {
          Sid    = "FindState"
          Effect = "Allow"
          Action = [
            "s3:ListBucket",
          ]
          Resource = [
            "arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an",
          ]
        },
        {
          Sid    = "ReadState"
          Effect = "Allow"
          Action = [
            "s3:GetObject",
          ]
          Resource = [
            "arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an/platform/shared/platform/terraform.tfstate",
          ]
        },
        {
          Sid    = "LockState"
          Effect = "Allow"
          Action = [
            "s3:GetObject",
            "s3:PutObject",
            "s3:DeleteObject",
          ]
          Resource = [
            "arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an/platform/shared/platform/terraform.tfstate.tflock",
          ]
        },
        {
          Sid    = "ReadServices"
          Effect = "Allow"
          Action = [
            "ssm:GetParameter",
            "ssm:ListTagsForResource",
          ]
          Resource = [
            "arn:aws:ssm:ap-south-1:123456789012:parameter/vora/platform/release",
          ]
        },
        {
          Sid    = "ListServices"
          Effect = "Allow"
          Action = [
            "ssm:DescribeParameters",
          ]
          Resource = [
            "*",
          ]
        },
        {
          Sid    = "ReadApprovedPlan"
          Effect = "Allow"
          Action = [
            "s3:GetObject",
            "s3:GetObjectVersion",
          ]
          Resource = [
            "arn:aws:s3:::vora-terraform-plans-123456789012-ap-south-1-an/platform/shared/platform/*",
          ]
        },
        {
          Sid    = "WriteState"
          Effect = "Allow"
          Action = [
            "s3:PutObject",
          ]
          Resource = [
            "arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an/platform/shared/platform/terraform.tfstate",
          ]
        },
        {
          Sid    = "ManageServices"
          Effect = "Allow"
          Action = [
            "ssm:AddTagsToResource",
            "ssm:PutParameter",
            "ssm:RemoveTagsFromResource",
          ]
          Resource = [
            "arn:aws:ssm:ap-south-1:123456789012:parameter/vora/platform/release",
          ]
        },
      ]
    }
    error_message = "The deploy role must change only the platform state and the release record."
  }

  assert {
    condition = jsondecode(aws_iam_policy.pipeline_boundary[0].policy) == {
      Version = "2012-10-17"
      Statement = [
        {
          Sid    = "FindState"
          Effect = "Allow"
          Action = [
            "s3:ListBucket",
          ]
          Resource = [
            "arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an",
          ]
        },
        {
          Sid    = "ReadState"
          Effect = "Allow"
          Action = [
            "s3:GetObject",
          ]
          Resource = [
            "arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an/platform/shared/platform/terraform.tfstate",
          ]
        },
        {
          Sid    = "LockState"
          Effect = "Allow"
          Action = [
            "s3:GetObject",
            "s3:PutObject",
            "s3:DeleteObject",
          ]
          Resource = [
            "arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an/platform/shared/platform/terraform.tfstate.tflock",
          ]
        },
        {
          Sid    = "ReadServices"
          Effect = "Allow"
          Action = [
            "ssm:GetParameter",
            "ssm:ListTagsForResource",
          ]
          Resource = [
            "arn:aws:ssm:ap-south-1:123456789012:parameter/vora/platform/release",
          ]
        },
        {
          Sid    = "ListServices"
          Effect = "Allow"
          Action = [
            "ssm:DescribeParameters",
          ]
          Resource = [
            "*",
          ]
        },
        {
          Sid    = "StorePlan"
          Effect = "Allow"
          Action = [
            "s3:PutObject",
          ]
          Resource = [
            "arn:aws:s3:::vora-terraform-plans-123456789012-ap-south-1-an/platform/shared/platform/*",
          ]
        },
        {
          Sid    = "ReadApprovedPlan"
          Effect = "Allow"
          Action = [
            "s3:GetObject",
            "s3:GetObjectVersion",
          ]
          Resource = [
            "arn:aws:s3:::vora-terraform-plans-123456789012-ap-south-1-an/platform/shared/platform/*",
          ]
        },
        {
          Sid    = "WriteState"
          Effect = "Allow"
          Action = [
            "s3:PutObject",
          ]
          Resource = [
            "arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an/platform/shared/platform/terraform.tfstate",
          ]
        },
        {
          Sid    = "ManageServices"
          Effect = "Allow"
          Action = [
            "ssm:AddTagsToResource",
            "ssm:PutParameter",
            "ssm:RemoveTagsFromResource",
          ]
          Resource = [
            "arn:aws:ssm:ap-south-1:123456789012:parameter/vora/platform/release",
          ]
        },
        {
          Sid    = "DenyOtherServices"
          Effect = "Deny"
          NotAction = [
            "s3:*",
            "sts:GetCallerIdentity",
            "ssm:GetParameter",
            "ssm:ListTagsForResource",
            "ssm:DescribeParameters",
            "ssm:AddTagsToResource",
            "ssm:PutParameter",
            "ssm:RemoveTagsFromResource",
          ]
          Resource = "*"
        },
        {
          Sid    = "DenyOtherStorage"
          Effect = "Deny"
          Action = "s3:*"
          NotResource = [
            "arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an",
            "arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an/platform/shared/platform/terraform.tfstate",
            "arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an/platform/shared/platform/terraform.tfstate.tflock",
            "arn:aws:s3:::vora-terraform-plans-123456789012-ap-south-1-an/platform/shared/platform/*",
          ]
        },
        {
          Sid       = "DenyStateBucketChanges"
          Effect    = "Deny"
          NotAction = "s3:ListBucket"
          Resource  = "arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an"
        },
        {
          Sid      = "DenyVersionDeletion"
          Effect   = "Deny"
          Action   = "s3:DeleteObjectVersion"
          Resource = "*"
        },
      ]
    }
    error_message = "The boundary must keep its exact limits and every denial."
  }

  assert {
    condition     = length(aws_iam_policy.pipeline_boundary[0].policy) <= 6144
    error_message = "IAM limits a managed policy to 6,144 characters. This one has ${length(aws_iam_policy.pipeline_boundary[0].policy)}."
  }
}

run "secrets_are_separated_by_project" {
  command = plan

  assert {
    condition = jsondecode(aws_iam_policy.project_secrets_read.policy) == {
      Version = "2012-10-17"
      Statement = [
        {
          Sid      = "ReadOwnSecrets"
          Effect   = "Allow"
          Action   = ["secretsmanager:DescribeSecret", "secretsmanager:GetSecretValue"]
          Resource = "arn:aws:secretsmanager:ap-south-1:123456789012:secret:$${aws:PrincipalTag/secrets_project}/$${aws:PrincipalTag/secrets_environment}/*"
          Condition = {
            Null = {
              "aws:PrincipalTag/secrets_project"     = "false"
              "aws:PrincipalTag/secrets_environment" = "false"
            }
          }
        },
      ]
    }
    error_message = "A role must read only secrets under its own project and environment."
  }
}

run "rejects_wildcard_repository" {
  command = plan

  variables {
    github_repository = {
      owner         = "example-owner"
      owner_id      = "1001"
      name          = "*"
      repository_id = "2002"
    }
  }

  expect_failures = [var.github_repository]
}

run "rejects_owner_with_path" {
  command = plan

  variables {
    github_repository = {
      owner         = "example/other"
      owner_id      = "1001"
      name          = "example-repository"
      repository_id = "2002"
    }
  }

  expect_failures = [var.github_repository]
}

run "rejects_wildcard_owner_id" {
  command = plan

  variables {
    github_repository = {
      owner         = "example-owner"
      owner_id      = "*"
      name          = "example-repository"
      repository_id = "2002"
    }
  }

  expect_failures = [var.github_repository]
}

run "rejects_repository_id_with_text" {
  command = plan

  variables {
    github_repository = {
      owner         = "example-owner"
      owner_id      = "1001"
      name          = "example-repository"
      repository_id = "2002:environment"
    }
  }

  expect_failures = [var.github_repository]
}
