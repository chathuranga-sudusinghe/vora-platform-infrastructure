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
  for_each = local.pipeline_roles

  name        = "${local.name_prefix}-${each.key}-boundary"
  description = "Upper limit for the ${each.key} role."
  policy      = jsonencode(local.pipeline_boundaries[each.key])
}

resource "aws_iam_role" "pipeline" {
  for_each = local.pipeline_roles

  name                 = "${local.name_prefix}-${each.key}"
  description          = each.value.description
  assume_role_policy   = jsonencode(each.value.trust_policy)
  permissions_boundary = aws_iam_policy.pipeline_boundary[each.key].arn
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
    audit  = "${var.project}-audit"
    deploy = "${var.project}-deploy"
  }

  pipeline_role_descriptions = {
    plan   = "Reads the audit and platform stacks, stores plans and sends pipeline messages. Cannot change resources."
    audit  = "Applies an approved plan to the audit stack."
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

  # Stacks that each role works with. The platform deploy role has no access to the
  # audit stack, because that stack watches it.
  pipeline_stacks = {
    plan   = ["audit", "platform"]
    audit  = ["audit"]
    deploy = ["platform"]
  }

  state_bucket_arn = "arn:aws:s3:::${local.terraform_state_bucket}"

  pipeline_state_keys = {
    for stack in ["audit", "platform"] : stack => "${var.project}/${var.environment}/${stack}/terraform.tfstate"
  }
  pipeline_state_objects = {
    for role, stacks in local.pipeline_stacks : role => [
      for stack in stacks : "${local.state_bucket_arn}/${local.pipeline_state_keys[stack]}"
    ]
  }
  pipeline_lock_objects = {
    for role, objects in local.pipeline_state_objects : role => [for object in objects : "${object}.tflock"]
  }

  # Private plans, and the Terraform output that must not appear in public logs.
  pipeline_plan_objects = {
    for role, stacks in local.pipeline_stacks : role => [
      for stack in stacks : "arn:aws:s3:::${local.terraform_plan_bucket}/${var.project}/${var.environment}/${stack}/plans/*"
    ]
  }
  pipeline_log_objects = {
    for role, stacks in local.pipeline_stacks : role => [
      for stack in stacks : "arn:aws:s3:::${local.terraform_plan_bucket}/${var.project}/${var.environment}/${stack}/logs/*"
    ]
  }

  # Resources of the platform stack. To add a service, add its exact actions and
  # resources below. The boundaries follow these lists, except for S3, which also
  # needs a change in pipeline_storage.
  release_parameter     = "arn:aws:ssm:${var.aws_region}:${var.aws_account_id}:parameter/vora/${var.project}/release"
  service_read_actions  = ["ssm:GetParameter", "ssm:ListTagsForResource"]
  service_list_actions  = ["ssm:DescribeParameters"]
  service_write_actions = ["ssm:AddTagsToResource", "ssm:PutParameter", "ssm:RemoveTagsFromResource"]

  # Resources of the audit stack, with the exact names that the stack uses. A rule
  # has the same name in every Region that it needs.
  audit_bucket_arn = "arn:aws:s3:::${local.audit_log_bucket}"
  audit_trail_arn  = "arn:aws:cloudtrail:${var.aws_region}:${var.aws_account_id}:trail/${local.name_prefix}-audit"
  alert_topic_arn  = "arn:aws:sns:${var.aws_region}:${var.aws_account_id}:${local.name_prefix}-alerts"
  alert_rule_arns = [
    for rule in ["forward-alerts", "privileged-use", "security-events"] :
    "arn:aws:events:*:${var.aws_account_id}:rule/${local.name_prefix}-${rule}"
  ]

  # s3:Get* applies to the bucket itself here, so it reads settings and no log file.
  audit_bucket_read_actions = ["s3:Get*", "s3:ListBucket", "s3:ListTagsForResource"]
  audit_bucket_write_actions = [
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
  audit_read_actions = [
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
  audit_list_actions = ["cloudtrail:DescribeTrails"]

  # No action here deletes a resource, stops the trail or removes an alert.
  audit_write_actions = [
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

  # Every pipeline role reads its state and holds the lock.
  state_statements = {
    for role, objects in local.pipeline_state_objects : role => [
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
        Resource = objects
      },
      {
        Sid      = "LockState"
        Effect   = "Allow"
        Action   = ["s3:GetObject", "s3:PutObject", "s3:DeleteObject"]
        Resource = local.pipeline_lock_objects[role]
      },
      {
        Sid      = "StoreLogs"
        Effect   = "Allow"
        Action   = ["s3:PutObject"]
        Resource = local.pipeline_log_objects[role]
      },
    ]
  }

  # Only the roles that apply a plan have these.
  apply_statements = {
    for role in ["audit", "deploy"] : role => [
      {
        Sid      = "ReadApprovedPlan"
        Effect   = "Allow"
        Action   = ["s3:GetObject", "s3:GetObjectVersion"]
        Resource = local.pipeline_plan_objects[role]
      },
      {
        Sid      = "WriteState"
        Effect   = "Allow"
        Action   = ["s3:PutObject"]
        Resource = local.pipeline_state_objects[role]
      },
    ]
  }

  read_platform_statements = [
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

  # The trail, the topic with its subscriptions, and the rules. Each action applies
  # only to its own kind of resource.
  audit_resources = concat([local.audit_trail_arn, local.alert_topic_arn, "${local.alert_topic_arn}:*"], local.alert_rule_arns)

  read_audit_statements = [
    {
      Sid      = "ReadAuditSettings"
      Effect   = "Allow"
      Action   = local.audit_read_actions
      Resource = local.audit_resources
    },
    {
      # It shows the names of log files, never their contents.
      Sid      = "ReadLogBucketSettings"
      Effect   = "Allow"
      Action   = local.audit_bucket_read_actions
      Resource = [local.audit_bucket_arn]
    },
    local.list_trails_statement,
  ]

  # This list has no resource-level permissions.
  list_trails_statement = {
    Sid      = "ListTrails"
    Effect   = "Allow"
    Action   = local.audit_list_actions
    Resource = ["*"]
  }

  pipeline_statements = {
    plan = concat(local.state_statements["plan"], local.read_audit_statements, local.read_platform_statements, [
      {
        Sid      = "StorePlan"
        Effect   = "Allow"
        Action   = ["s3:PutObject"]
        Resource = local.pipeline_plan_objects["plan"]
      },
      {
        Sid      = "SendPipelineMessages"
        Effect   = "Allow"
        Action   = ["sns:Publish"]
        Resource = [local.alert_topic_arn]
      },
    ])

    audit = concat(local.state_statements["audit"], local.apply_statements["audit"], [
      {
        Sid      = "ManageAuditSettings"
        Effect   = "Allow"
        Action   = concat(local.audit_read_actions, local.audit_write_actions)
        Resource = local.audit_resources
      },
      {
        Sid      = "ManageLogBucket"
        Effect   = "Allow"
        Action   = concat(local.audit_bucket_read_actions, local.audit_bucket_write_actions)
        Resource = [local.audit_bucket_arn]
      },
      local.list_trails_statement,
      {
        # Every target in the request must be the alert topic or the event bus of
        # the home Region. This key does not cover a dead-letter queue.
        Sid      = "RouteAlerts"
        Effect   = "Allow"
        Action   = ["events:PutTargets"]
        Resource = local.alert_rule_arns
        Condition = {
          "ForAllValues:ArnEquals" = { "events:TargetArn" = [local.alert_topic_arn, local.home_event_bus_arn] }
          Null                     = { "events:TargetArn" = "false" }
        }
      },
      {
        Sid       = "SubscribeByEmail"
        Effect    = "Allow"
        Action    = ["sns:Subscribe"]
        Resource  = [local.alert_topic_arn]
        Condition = { StringEquals = { "sns:Protocol" = "email" } }
      },
      {
        # The role can only send events to the event bus of the home Region.
        Sid       = "UseAlertForwarder"
        Effect    = "Allow"
        Action    = ["iam:PassRole"]
        Resource  = ["arn:aws:iam::${var.aws_account_id}:role/${local.alert_forwarder_name}"]
        Condition = { StringEquals = { "iam:PassedToService" = "events.amazonaws.com" } }
      },
    ])

    deploy = concat(local.state_statements["deploy"], local.apply_statements["deploy"], local.read_platform_statements, [
      {
        Sid      = "ManageServices"
        Effect   = "Allow"
        Action   = local.service_write_actions
        Resource = [local.release_parameter]
      },
    ])
  }

  # Everything in S3 that a role can reach.
  pipeline_storage = {
    for role in keys(local.pipeline_stacks) : role => concat(
      [local.state_bucket_arn],
      local.pipeline_state_objects[role],
      local.pipeline_lock_objects[role],
      local.pipeline_plan_objects[role],
      local.pipeline_log_objects[role],
      role == "deploy" ? [] : [local.audit_bucket_arn],
    )
  }

  # A role gets only what both its own policy and its boundary allow. The denials
  # are explicit because a resource policy, such as a bucket policy, can grant
  # access to a role session despite an implicit denial here.
  pipeline_boundaries = {
    for role, statements in local.pipeline_statements : role => {
      Version = "2012-10-17"
      Statement = concat(statements, [
        {
          Sid    = "DenyOtherServices"
          Effect = "Deny"
          NotAction = concat(
            ["s3:*", "sts:GetCallerIdentity"],
            [for action in distinct(flatten(statements[*].Action)) : action if !startswith(action, "s3:")],
          )
          Resource = "*"
        },
        {
          # Covers the bootstrap state, log files and the settings of other buckets.
          Sid         = "DenyOtherStorage"
          Effect      = "Deny"
          Action      = "s3:*"
          NotResource = local.pipeline_storage[role]
        },
        {
          Sid       = "DenyStateBucketChanges"
          Effect    = "Deny"
          NotAction = "s3:ListBucket"
          Resource  = local.state_bucket_arn
        },
        {
          Sid       = "DenyOtherLogBucketAccess"
          Effect    = "Deny"
          NotAction = concat(local.audit_bucket_read_actions, role == "audit" ? local.audit_bucket_write_actions : [])
          Resource  = local.audit_bucket_arn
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
}
