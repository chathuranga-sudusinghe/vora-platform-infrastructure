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
    condition     = toset(keys(aws_iam_role.pipeline)) == toset(["plan", "audit", "deploy"])
    error_message = "There must be exactly one plan, one audit and one deploy role."
  }

  # Compares the complete policy, so another statement or operator fails.
  assert {
    condition = alltrue([
      for role in ["plan", "audit", "deploy"] : jsondecode(aws_iam_role.pipeline[role].assume_role_policy) == {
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
      for name, role in aws_iam_role.pipeline :
      role.permissions_boundary == "arn:aws:iam::123456789012:policy/mock" && role.max_session_duration == 3600
    ])
    error_message = "Each role needs the permission boundary and a one-hour limit."
  }

  # The expected policies are complete, so any added action, resource or condition
  # fails.
  assert {
    condition = jsondecode(aws_iam_role_policy.pipeline["plan"].policy) == {
      Version = "2012-10-17"
      Statement = [
        {
          Sid      = "FindState"
          Effect   = "Allow"
          Action   = ["s3:ListBucket"]
          Resource = ["arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an"]
        },
        {
          Sid    = "ReadState"
          Effect = "Allow"
          Action = ["s3:GetObject"]
          Resource = [
            "arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an/platform/shared/audit/terraform.tfstate",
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
            "arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an/platform/shared/audit/terraform.tfstate.tflock",
            "arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an/platform/shared/platform/terraform.tfstate.tflock",
          ]
        },
        {
          Sid    = "StoreLogs"
          Effect = "Allow"
          Action = ["s3:PutObject"]
          Resource = [
            "arn:aws:s3:::vora-terraform-plans-123456789012-ap-south-1-an/platform/shared/audit/logs/*",
            "arn:aws:s3:::vora-terraform-plans-123456789012-ap-south-1-an/platform/shared/platform/logs/*",
          ]
        },
        {
          Sid    = "ReadAuditSettings"
          Effect = "Allow"
          Action = [
            "cloudtrail:GetEventSelectors",
            "cloudtrail:GetInsightSelectors",
            "cloudtrail:GetTrailStatus",
            "cloudtrail:ListTags",
            "events:DescribeRule",
            "events:ListTagsForResource",
            "events:ListTargetsByRule",
            "sns:GetSubscriptionAttributes",
            "sns:GetTopicAttributes",
            "sns:ListTagsForResource",
          ]
          Resource = [
            "arn:aws:cloudtrail:ap-south-1:123456789012:trail/vora-platform-audit",
            "arn:aws:sns:ap-south-1:123456789012:vora-platform-alerts",
            "arn:aws:sns:ap-south-1:123456789012:vora-platform-alerts:*",
            "arn:aws:events:*:123456789012:rule/vora-platform-forward-alerts",
            "arn:aws:events:*:123456789012:rule/vora-platform-privileged-use",
            "arn:aws:events:*:123456789012:rule/vora-platform-security-events",
          ]
        },
        {
          Sid    = "ReadLogBucketSettings"
          Effect = "Allow"
          Action = [
            "s3:Get*",
            "s3:ListBucket",
            "s3:ListTagsForResource",
          ]
          Resource = ["arn:aws:s3:::vora-audit-logs-123456789012-ap-south-1-an"]
        },
        {
          Sid      = "ListTrails"
          Effect   = "Allow"
          Action   = ["cloudtrail:DescribeTrails"]
          Resource = ["*"]
        },
        {
          Sid    = "ReadServices"
          Effect = "Allow"
          Action = [
            "ssm:GetParameter",
            "ssm:ListTagsForResource",
          ]
          Resource = ["arn:aws:ssm:ap-south-1:123456789012:parameter/vora/platform/release"]
        },
        {
          Sid      = "ListServices"
          Effect   = "Allow"
          Action   = ["ssm:DescribeParameters"]
          Resource = ["*"]
        },
        {
          Sid    = "StorePlan"
          Effect = "Allow"
          Action = ["s3:PutObject"]
          Resource = [
            "arn:aws:s3:::vora-terraform-plans-123456789012-ap-south-1-an/platform/shared/audit/plans/*",
            "arn:aws:s3:::vora-terraform-plans-123456789012-ap-south-1-an/platform/shared/platform/plans/*",
          ]
        },
        {
          Sid      = "SendPipelineMessages"
          Effect   = "Allow"
          Action   = ["sns:Publish"]
          Resource = ["arn:aws:sns:ap-south-1:123456789012:vora-platform-alerts"]
        },
      ]
    }
    error_message = "The plan role must only read, hold state locks, store plans and logs, and send messages."
  }

  assert {
    condition = jsondecode(aws_iam_role_policy.pipeline["audit"].policy) == {
      Version = "2012-10-17"
      Statement = [
        {
          Sid      = "FindState"
          Effect   = "Allow"
          Action   = ["s3:ListBucket"]
          Resource = ["arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an"]
        },
        {
          Sid      = "ReadState"
          Effect   = "Allow"
          Action   = ["s3:GetObject"]
          Resource = ["arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an/platform/shared/audit/terraform.tfstate"]
        },
        {
          Sid    = "LockState"
          Effect = "Allow"
          Action = [
            "s3:GetObject",
            "s3:PutObject",
            "s3:DeleteObject",
          ]
          Resource = ["arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an/platform/shared/audit/terraform.tfstate.tflock"]
        },
        {
          Sid      = "StoreLogs"
          Effect   = "Allow"
          Action   = ["s3:PutObject"]
          Resource = ["arn:aws:s3:::vora-terraform-plans-123456789012-ap-south-1-an/platform/shared/audit/logs/*"]
        },
        {
          Sid    = "ReadApprovedPlan"
          Effect = "Allow"
          Action = [
            "s3:GetObject",
            "s3:GetObjectVersion",
          ]
          Resource = ["arn:aws:s3:::vora-terraform-plans-123456789012-ap-south-1-an/platform/shared/audit/plans/*"]
        },
        {
          Sid      = "WriteState"
          Effect   = "Allow"
          Action   = ["s3:PutObject"]
          Resource = ["arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an/platform/shared/audit/terraform.tfstate"]
        },
        {
          Sid    = "ManageAuditSettings"
          Effect = "Allow"
          Action = [
            "cloudtrail:GetEventSelectors",
            "cloudtrail:GetInsightSelectors",
            "cloudtrail:GetTrailStatus",
            "cloudtrail:ListTags",
            "events:DescribeRule",
            "events:ListTagsForResource",
            "events:ListTargetsByRule",
            "sns:GetSubscriptionAttributes",
            "sns:GetTopicAttributes",
            "sns:ListTagsForResource",
            "cloudtrail:AddTags",
            "cloudtrail:CreateTrail",
            "cloudtrail:RemoveTags",
            "cloudtrail:StartLogging",
            "cloudtrail:UpdateTrail",
            "events:PutRule",
            "events:TagResource",
            "events:UntagResource",
            "sns:CreateTopic",
            "sns:SetTopicAttributes",
            "sns:TagResource",
            "sns:UntagResource",
          ]
          Resource = [
            "arn:aws:cloudtrail:ap-south-1:123456789012:trail/vora-platform-audit",
            "arn:aws:sns:ap-south-1:123456789012:vora-platform-alerts",
            "arn:aws:sns:ap-south-1:123456789012:vora-platform-alerts:*",
            "arn:aws:events:*:123456789012:rule/vora-platform-forward-alerts",
            "arn:aws:events:*:123456789012:rule/vora-platform-privileged-use",
            "arn:aws:events:*:123456789012:rule/vora-platform-security-events",
          ]
        },
        {
          Sid    = "ManageLogBucket"
          Effect = "Allow"
          Action = [
            "s3:Get*",
            "s3:ListBucket",
            "s3:ListTagsForResource",
            "s3:CreateBucket",
            "s3:PutBucketOwnershipControls",
            "s3:PutBucketPolicy",
            "s3:PutBucketPublicAccessBlock",
            "s3:PutBucketVersioning",
            "s3:PutEncryptionConfiguration",
            "s3:PutLifecycleConfiguration",
            "s3:TagResource",
            "s3:UntagResource",
          ]
          Resource = ["arn:aws:s3:::vora-audit-logs-123456789012-ap-south-1-an"]
        },
        {
          Sid      = "ListTrails"
          Effect   = "Allow"
          Action   = ["cloudtrail:DescribeTrails"]
          Resource = ["*"]
        },
        {
          Sid    = "RouteAlerts"
          Effect = "Allow"
          Action = ["events:PutTargets"]
          Resource = [
            "arn:aws:events:*:123456789012:rule/vora-platform-forward-alerts",
            "arn:aws:events:*:123456789012:rule/vora-platform-privileged-use",
            "arn:aws:events:*:123456789012:rule/vora-platform-security-events",
          ]
          Condition = {
            "ForAllValues:ArnEquals" = {
              "events:TargetArn" = [
                "arn:aws:sns:ap-south-1:123456789012:vora-platform-alerts",
                "arn:aws:events:ap-south-1:123456789012:event-bus/default",
              ]
            }
            Null = {
              "events:TargetArn" = "false"
            }
          }
        },
        {
          Sid      = "SubscribeByEmail"
          Effect   = "Allow"
          Action   = ["sns:Subscribe"]
          Resource = ["arn:aws:sns:ap-south-1:123456789012:vora-platform-alerts"]
          Condition = {
            StringEquals = {
              "sns:Protocol" = "email"
            }
          }
        },
        {
          Sid      = "UseAlertForwarder"
          Effect   = "Allow"
          Action   = ["iam:PassRole"]
          Resource = ["arn:aws:iam::123456789012:role/vora-platform-alert-forwarder"]
          Condition = {
            StringEquals = {
              "iam:PassedToService" = "events.amazonaws.com"
            }
          }
        },
      ]
    }
    error_message = "The audit role must change only the audit stack, and must not delete, stop or read logs."
  }

  assert {
    condition = jsondecode(aws_iam_role_policy.pipeline["deploy"].policy) == {
      Version = "2012-10-17"
      Statement = [
        {
          Sid      = "FindState"
          Effect   = "Allow"
          Action   = ["s3:ListBucket"]
          Resource = ["arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an"]
        },
        {
          Sid      = "ReadState"
          Effect   = "Allow"
          Action   = ["s3:GetObject"]
          Resource = ["arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an/platform/shared/platform/terraform.tfstate"]
        },
        {
          Sid    = "LockState"
          Effect = "Allow"
          Action = [
            "s3:GetObject",
            "s3:PutObject",
            "s3:DeleteObject",
          ]
          Resource = ["arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an/platform/shared/platform/terraform.tfstate.tflock"]
        },
        {
          Sid      = "StoreLogs"
          Effect   = "Allow"
          Action   = ["s3:PutObject"]
          Resource = ["arn:aws:s3:::vora-terraform-plans-123456789012-ap-south-1-an/platform/shared/platform/logs/*"]
        },
        {
          Sid    = "ReadApprovedPlan"
          Effect = "Allow"
          Action = [
            "s3:GetObject",
            "s3:GetObjectVersion",
          ]
          Resource = ["arn:aws:s3:::vora-terraform-plans-123456789012-ap-south-1-an/platform/shared/platform/plans/*"]
        },
        {
          Sid      = "WriteState"
          Effect   = "Allow"
          Action   = ["s3:PutObject"]
          Resource = ["arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an/platform/shared/platform/terraform.tfstate"]
        },
        {
          Sid    = "ReadServices"
          Effect = "Allow"
          Action = [
            "ssm:GetParameter",
            "ssm:ListTagsForResource",
          ]
          Resource = ["arn:aws:ssm:ap-south-1:123456789012:parameter/vora/platform/release"]
        },
        {
          Sid      = "ListServices"
          Effect   = "Allow"
          Action   = ["ssm:DescribeParameters"]
          Resource = ["*"]
        },
        {
          Sid    = "ManageServices"
          Effect = "Allow"
          Action = [
            "ssm:AddTagsToResource",
            "ssm:PutParameter",
            "ssm:RemoveTagsFromResource",
          ]
          Resource = ["arn:aws:ssm:ap-south-1:123456789012:parameter/vora/platform/release"]
        },
      ]
    }
    error_message = "The deploy role must change only the platform state and the release record."
  }

  # Each boundary is the policy of its role, checked above, plus the denials below.
  assert {
    condition = alltrue([
      for role, boundary in aws_iam_policy.pipeline_boundary :
      jsonencode(slice(jsondecode(boundary.policy).Statement, 0, length(jsondecode(boundary.policy).Statement) - 5)) ==
      jsonencode(jsondecode(aws_iam_role_policy.pipeline[role].policy).Statement)
    ])
    error_message = "A boundary must allow exactly what the policy of its role allows."
  }

  assert {
    condition = [
      for statement in jsondecode(aws_iam_policy.pipeline_boundary["plan"].policy).Statement : statement if statement.Effect == "Deny"
      ] == [
      {
        Sid    = "DenyOtherServices"
        Effect = "Deny"
        NotAction = [
          "s3:*",
          "sts:GetCallerIdentity",
          "cloudtrail:GetEventSelectors",
          "cloudtrail:GetInsightSelectors",
          "cloudtrail:GetTrailStatus",
          "cloudtrail:ListTags",
          "events:DescribeRule",
          "events:ListTagsForResource",
          "events:ListTargetsByRule",
          "sns:GetSubscriptionAttributes",
          "sns:GetTopicAttributes",
          "sns:ListTagsForResource",
          "cloudtrail:DescribeTrails",
          "ssm:GetParameter",
          "ssm:ListTagsForResource",
          "ssm:DescribeParameters",
          "sns:Publish",
        ]
        Resource = "*"
      },
      {
        Sid    = "DenyOtherStorage"
        Effect = "Deny"
        Action = "s3:*"
        NotResource = [
          "arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an",
          "arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an/platform/shared/audit/terraform.tfstate",
          "arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an/platform/shared/platform/terraform.tfstate",
          "arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an/platform/shared/audit/terraform.tfstate.tflock",
          "arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an/platform/shared/platform/terraform.tfstate.tflock",
          "arn:aws:s3:::vora-terraform-plans-123456789012-ap-south-1-an/platform/shared/audit/plans/*",
          "arn:aws:s3:::vora-terraform-plans-123456789012-ap-south-1-an/platform/shared/platform/plans/*",
          "arn:aws:s3:::vora-terraform-plans-123456789012-ap-south-1-an/platform/shared/audit/logs/*",
          "arn:aws:s3:::vora-terraform-plans-123456789012-ap-south-1-an/platform/shared/platform/logs/*",
          "arn:aws:s3:::vora-audit-logs-123456789012-ap-south-1-an",
        ]
      },
      {
        Sid       = "DenyStateBucketChanges"
        Effect    = "Deny"
        NotAction = "s3:ListBucket"
        Resource  = "arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an"
      },
      {
        Sid       = "DenyOtherLogBucketAccess"
        Effect    = "Deny"
        NotAction = ["s3:Get*", "s3:ListBucket", "s3:ListTagsForResource"]
        Resource  = "arn:aws:s3:::vora-audit-logs-123456789012-ap-south-1-an"
      },
      {
        Sid      = "DenyVersionDeletion"
        Effect   = "Deny"
        Action   = "s3:DeleteObjectVersion"
        Resource = "*"
      },
    ]
    error_message = "The boundary of the plan role must keep every denial."
  }

  assert {
    condition = [
      for statement in jsondecode(aws_iam_policy.pipeline_boundary["audit"].policy).Statement : statement if statement.Effect == "Deny"
      ] == [
      {
        Sid    = "DenyOtherServices"
        Effect = "Deny"
        NotAction = [
          "s3:*",
          "sts:GetCallerIdentity",
          "cloudtrail:GetEventSelectors",
          "cloudtrail:GetInsightSelectors",
          "cloudtrail:GetTrailStatus",
          "cloudtrail:ListTags",
          "events:DescribeRule",
          "events:ListTagsForResource",
          "events:ListTargetsByRule",
          "sns:GetSubscriptionAttributes",
          "sns:GetTopicAttributes",
          "sns:ListTagsForResource",
          "cloudtrail:AddTags",
          "cloudtrail:CreateTrail",
          "cloudtrail:RemoveTags",
          "cloudtrail:StartLogging",
          "cloudtrail:UpdateTrail",
          "events:PutRule",
          "events:TagResource",
          "events:UntagResource",
          "sns:CreateTopic",
          "sns:SetTopicAttributes",
          "sns:TagResource",
          "sns:UntagResource",
          "cloudtrail:DescribeTrails",
          "events:PutTargets",
          "sns:Subscribe",
          "iam:PassRole",
        ]
        Resource = "*"
      },
      {
        Sid    = "DenyOtherStorage"
        Effect = "Deny"
        Action = "s3:*"
        NotResource = [
          "arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an",
          "arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an/platform/shared/audit/terraform.tfstate",
          "arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an/platform/shared/audit/terraform.tfstate.tflock",
          "arn:aws:s3:::vora-terraform-plans-123456789012-ap-south-1-an/platform/shared/audit/plans/*",
          "arn:aws:s3:::vora-terraform-plans-123456789012-ap-south-1-an/platform/shared/audit/logs/*",
          "arn:aws:s3:::vora-audit-logs-123456789012-ap-south-1-an",
        ]
      },
      {
        Sid       = "DenyStateBucketChanges"
        Effect    = "Deny"
        NotAction = "s3:ListBucket"
        Resource  = "arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an"
      },
      {
        Sid    = "DenyOtherLogBucketAccess"
        Effect = "Deny"
        NotAction = [
          "s3:Get*",
          "s3:ListBucket",
          "s3:ListTagsForResource",
          "s3:CreateBucket",
          "s3:PutBucketOwnershipControls",
          "s3:PutBucketPolicy",
          "s3:PutBucketPublicAccessBlock",
          "s3:PutBucketVersioning",
          "s3:PutEncryptionConfiguration",
          "s3:PutLifecycleConfiguration",
          "s3:TagResource",
          "s3:UntagResource",
        ]
        Resource = "arn:aws:s3:::vora-audit-logs-123456789012-ap-south-1-an"
      },
      {
        Sid      = "DenyVersionDeletion"
        Effect   = "Deny"
        Action   = "s3:DeleteObjectVersion"
        Resource = "*"
      },
    ]
    error_message = "The boundary of the audit role must keep every denial."
  }

  assert {
    condition = [
      for statement in jsondecode(aws_iam_policy.pipeline_boundary["deploy"].policy).Statement : statement if statement.Effect == "Deny"
      ] == [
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
          "arn:aws:s3:::vora-terraform-plans-123456789012-ap-south-1-an/platform/shared/platform/plans/*",
          "arn:aws:s3:::vora-terraform-plans-123456789012-ap-south-1-an/platform/shared/platform/logs/*",
        ]
      },
      {
        Sid       = "DenyStateBucketChanges"
        Effect    = "Deny"
        NotAction = "s3:ListBucket"
        Resource  = "arn:aws:s3:::vora-terraform-state-123456789012-ap-south-1-an"
      },
      {
        Sid    = "DenyOtherLogBucketAccess"
        Effect = "Deny"
        NotAction = [
          "s3:Get*",
          "s3:ListBucket",
          "s3:ListTagsForResource",
        ]
        Resource = "arn:aws:s3:::vora-audit-logs-123456789012-ap-south-1-an"
      },
      {
        Sid      = "DenyVersionDeletion"
        Effect   = "Deny"
        Action   = "s3:DeleteObjectVersion"
        Resource = "*"
      },
    ]
    error_message = "The boundary of the deploy role must keep every denial."
  }

  assert {
    condition     = alltrue([for boundary in aws_iam_policy.pipeline_boundary : length(boundary.policy) <= 6144])
    error_message = "IAM limits a managed policy to 6,144 characters. Lengths: ${jsonencode({ for role, boundary in aws_iam_policy.pipeline_boundary : role => length(boundary.policy) })}."
  }
}

run "alert_forwarder_only_sends_events_home" {
  command = plan

  assert {
    condition = jsondecode(aws_iam_role.alert_forwarder.assume_role_policy) == {
      Version = "2012-10-17"
      Statement = [
        {
          Sid       = "ForwardingRules"
          Effect    = "Allow"
          Principal = { Service = "events.amazonaws.com" }
          Action    = "sts:AssumeRole"
          Condition = {
            StringEquals = { "aws:SourceAccount" = "123456789012" }
            ArnLike      = { "aws:SourceArn" = "arn:aws:events:*:123456789012:rule/vora-platform-forward-alerts" }
          }
        },
      ]
    }
    error_message = "Only the forwarding rules of this account may use the role."
  }

  assert {
    condition = jsondecode(aws_iam_role_policy.alert_forwarder.policy) == {
      Version = "2012-10-17"
      Statement = [
        {
          Sid      = "SendToHomeRegion"
          Effect   = "Allow"
          Action   = "events:PutEvents"
          Resource = "arn:aws:events:ap-south-1:123456789012:event-bus/default"
        },
      ]
    }
    error_message = "The role must only send events to the event bus of the home Region."
  }

  assert {
    condition     = aws_iam_role.alert_forwarder.name == "vora-platform-alert-forwarder" && aws_iam_role_policy.alert_forwarder.role == aws_iam_role.alert_forwarder.name
    error_message = "The audit stack expects this exact role name."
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

run "rejects_state_bucket_with_the_audit_name" {
  command = plan

  variables {
    state_bucket_prefix = "vora-audit-logs"
  }

  expect_failures = [var.state_bucket_prefix]
}

run "rejects_plan_bucket_with_the_audit_name" {
  command = plan

  variables {
    plan_bucket_prefix = "vora-audit-logs"
  }

  expect_failures = [var.plan_bucket_prefix]
}
