# Copyright 2026 Chathuranga Sudusinghe
# SPDX-License-Identifier: Apache-2.0

# GitHub Actions signs in with short-lived OIDC tokens, so no AWS key is stored.
# Nothing here is created until github_repository is set.

resource "aws_iam_openid_connect_provider" "github" {
  count = var.github_repository == null ? 0 : 1

  url            = "https://${local.github_oidc_host}"
  client_id_list = ["sts.amazonaws.com"]
}

resource "aws_iam_policy" "pipeline_boundary" {
  count = var.github_repository == null ? 0 : 1

  name        = "${local.name_prefix}-pipeline-boundary"
  description = "Upper limit for the platform pipeline roles."
  policy      = jsonencode(local.pipeline_boundary_policy)
}

resource "aws_iam_role" "pipeline" {
  for_each = local.pipeline_roles

  name                 = "${local.name_prefix}-${each.key}"
  description          = each.value.description
  assume_role_policy   = jsonencode(each.value.trust_policy)
  permissions_boundary = aws_iam_policy.pipeline_boundary[0].arn
  max_session_duration = 3600
}

resource "aws_iam_role_policy" "pipeline" {
  for_each = local.pipeline_roles

  name   = "${local.name_prefix}-${each.key}"
  role   = aws_iam_role.pipeline[each.key].name
  policy = jsonencode({ Version = "2012-10-17", Statement = local.pipeline_statements[each.key] })
}

locals {
  github_oidc_host = "token.actions.githubusercontent.com"

  # GitHub environment of each role. The name is part of the OIDC subject.
  github_environments = {
    plan   = "${var.project}-plan"
    deploy = "${var.project}-deploy"
  }

  pipeline_role_descriptions = {
    plan   = "Reads the platform stack and stores plans. Cannot change resources."
    deploy = "Applies an approved plan to the platform stack."
  }

  pipeline_roles = var.github_repository == null ? {} : {
    for role, github_environment in local.github_environments : role => {
      description = local.pipeline_role_descriptions[role]
      trust_policy = {
        Version = "2012-10-17"
        Statement = [
          {
            Sid       = "GitHubEnvironment"
            Effect    = "Allow"
            Principal = { Federated = aws_iam_openid_connect_provider.github[0].arn }
            Action    = "sts:AssumeRoleWithWebIdentity"
            Condition = {
              StringEquals = {
                "${local.github_oidc_host}:aud" = "sts.amazonaws.com"
                "${local.github_oidc_host}:sub" = "repo:${var.github_repository.owner}@${var.github_repository.owner_id}/${var.github_repository.name}@${var.github_repository.repository_id}:environment:${github_environment}"
              }
            }
          },
        ]
      }
    }
  }

  # What the pipeline manages in the platform stack. Audit logging and alerts belong
  # to this stack instead, because they watch the pipeline.
  platform_state_key    = "${var.project}/${var.environment}/platform/terraform.tfstate"
  state_bucket_arn      = "arn:aws:s3:::${local.terraform_state_bucket}"
  platform_state_object = "${local.state_bucket_arn}/${local.platform_state_key}"
  platform_plan_objects = "arn:aws:s3:::${local.terraform_plan_bucket}/${var.project}/${var.environment}/platform/*"

  # Version of the deployed release. To add a service, add its exact actions and
  # resources below. The boundary follows these lists, except for S3, which also
  # needs a change in DenyOtherStorage.
  release_parameter     = "arn:aws:ssm:${var.aws_region}:${var.aws_account_id}:parameter/vora/${var.project}/release"
  service_read_actions  = ["ssm:GetParameter", "ssm:ListTagsForResource"]
  service_list_actions  = ["ssm:DescribeParameters"]
  service_write_actions = ["ssm:AddTagsToResource", "ssm:PutParameter", "ssm:RemoveTagsFromResource"]

  # Both roles read the state and hold its lock.
  read_statements = [
    {
      # Without this, S3 answers 403 instead of 404 for a missing state file, and
      # the first plan fails. It shows object names of every stack, not contents.
      Sid      = "FindState"
      Effect   = "Allow"
      Action   = ["s3:ListBucket"]
      Resource = [local.state_bucket_arn]
    },
    {
      Sid      = "ReadState"
      Effect   = "Allow"
      Action   = ["s3:GetObject"]
      Resource = [local.platform_state_object]
    },
    {
      Sid      = "LockState"
      Effect   = "Allow"
      Action   = ["s3:GetObject", "s3:PutObject", "s3:DeleteObject"]
      Resource = ["${local.platform_state_object}.tflock"]
    },
    {
      Sid      = "ReadServices"
      Effect   = "Allow"
      Action   = local.service_read_actions
      Resource = [local.release_parameter]
    },
    {
      # Terraform needs this list, which has no resource-level permissions. It shows
      # names and settings of parameters, never values.
      Sid      = "ListServices"
      Effect   = "Allow"
      Action   = local.service_list_actions
      Resource = ["*"]
    },
  ]

  plan_statements = [
    {
      Sid      = "StorePlan"
      Effect   = "Allow"
      Action   = ["s3:PutObject"]
      Resource = [local.platform_plan_objects]
    },
  ]

  deploy_statements = [
    {
      Sid      = "ReadApprovedPlan"
      Effect   = "Allow"
      Action   = ["s3:GetObject", "s3:GetObjectVersion"]
      Resource = [local.platform_plan_objects]
    },
    {
      Sid      = "WriteState"
      Effect   = "Allow"
      Action   = ["s3:PutObject"]
      Resource = [local.platform_state_object]
    },
    {
      Sid      = "ManageServices"
      Effect   = "Allow"
      Action   = local.service_write_actions
      Resource = [local.release_parameter]
    },
  ]

  pipeline_statements = {
    plan   = concat(local.read_statements, local.plan_statements)
    deploy = concat(local.read_statements, local.deploy_statements)
  }

  # A role gets only what both its own policy and this boundary allow. The denials
  # are explicit because a resource policy, such as a bucket policy, can grant
  # access to a role session despite an implicit denial here.
  pipeline_boundary_policy = {
    Version = "2012-10-17"
    Statement = concat(local.read_statements, local.plan_statements, local.deploy_statements, [
      {
        Sid    = "DenyOtherServices"
        Effect = "Deny"
        NotAction = concat(
          ["s3:*", "sts:GetCallerIdentity"],
          local.service_read_actions,
          local.service_list_actions,
          local.service_write_actions,
        )
        Resource = "*"
      },
      {
        # Covers the bootstrap state, audit logs and the settings of every bucket.
        Sid    = "DenyOtherStorage"
        Effect = "Deny"
        Action = "s3:*"
        NotResource = [
          local.state_bucket_arn,
          local.platform_state_object,
          "${local.platform_state_object}.tflock",
          local.platform_plan_objects,
        ]
      },
      {
        Sid       = "DenyStateBucketChanges"
        Effect    = "Deny"
        NotAction = "s3:ListBucket"
        Resource  = local.state_bucket_arn
      },
      {
        Sid      = "DenyVersionDeletion"
        Effect   = "Deny"
        Action   = "s3:DeleteObjectVersion"
        Resource = "*"
      },
    ])
  }
}
