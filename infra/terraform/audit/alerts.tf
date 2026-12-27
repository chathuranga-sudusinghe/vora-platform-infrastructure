# Copyright 2026 Chathuranga Sudusinghe
# SPDX-License-Identifier: Apache-2.0

# Security alerts come from CloudTrail events and go to one email address.
#
# IAM events are recorded in us-east-1. Root sign-ins are recorded in us-east-1,
# us-east-2 or us-west-2:
# https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-aws-console-sign-in-events.html
# One rule in each of these Regions forwards matching events to the home Region, so
# there is one topic and one address to confirm.

locals {
  forwarding_regions = setsubtract(["us-east-1", "us-east-2", "us-west-2"], [var.aws_region])

  event_bus_arn      = "arn:aws:events:${var.aws_region}:${var.aws_account_id}:event-bus/default"
  forwarder_role_arn = "arn:aws:iam::${var.aws_account_id}:role/${local.name_prefix}-alert-forwarder"

  # The detail type is not used, because AWS documents and examples spell the one
  # for console sign-ins differently.
  security_events = {
    "$or" = [
      # Any change to identities, the trail, alert rules or the alert topic.
      { source = ["aws.iam", "aws.cloudtrail", "aws.events", "aws.sns"] },
      # Any change to the buckets for logs, state and plans.
      {
        source = ["aws.s3"]
        detail = {
          requestParameters = {
            bucketName = [
              local.log_bucket,
              "vora-terraform-state-${local.bucket_suffix}",
              "vora-terraform-plans-${local.bucket_suffix}",
            ]
          }
        }
      },
    ]
  }

  privileged_use = {
    "$or" = [
      # Any use of the root user, except by AWS services.
      { detail = { userIdentity = { type = ["Root"], invokedBy = [{ exists = false }] } } },
      # Every attempt to use a role that can change AWS.
      {
        source = ["aws.sts"]
        detail = {
          requestParameters = {
            roleArn = [
              for role in ["audit", "deploy"] : "arn:aws:iam::${var.aws_account_id}:role/${local.name_prefix}-${role}"
            ]
          }
        }
      },
    ]
  }

  # ENABLED matches only events that change something. Privileged use must also
  # match read-only events, such as signing in to a role, so it needs the wider state:
  # https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-service-event-cloudtrail.html
  alert_rules = {
    security-events = { pattern = local.security_events, state = "ENABLED" }
    privileged-use  = { pattern = local.privileged_use, state = "ENABLED_WITH_ALL_CLOUDTRAIL_MANAGEMENT_EVENTS" }
  }
}

resource "aws_cloudwatch_event_rule" "alert" {
  for_each = local.alert_rules

  name          = "${local.name_prefix}-${each.key}"
  description   = "Sends ${each.key} to the alert topic."
  event_pattern = jsonencode(each.value.pattern)
  state         = each.value.state
}

resource "aws_cloudwatch_event_target" "alert" {
  for_each = local.alert_rules

  rule      = aws_cloudwatch_event_rule.alert[each.key].name
  target_id = "alert-topic"
  arn       = aws_sns_topic.alerts.arn

  # AWS adds the values without checking them, so an email can contain text that
  # an attacker chose. It never contains links.
  input_transformer {
    input_paths = {
      event  = "$.detail.eventName"
      source = "$.source"
      region = "$.detail.awsRegion"
      time   = "$.detail.eventTime"
      type   = "$.detail.userIdentity.type"
      who    = "$.detail.userIdentity.arn"
      error  = "$.detail.errorCode"
    }
    input_template = "\"VORA security alert (${each.key}): <event> in <source>, Region <region>, at <time>. Identity: <type> <who>. Error: <error>. If you did not expect this, check CloudTrail.\""
  }
}

resource "aws_cloudwatch_event_rule" "forward" {
  for_each = local.forwarding_regions

  region        = each.key
  name          = "${local.name_prefix}-forward-alerts"
  description   = "Forwards events that need an alert to the home Region."
  event_pattern = jsonencode({ "$or" = concat(local.security_events["$or"], local.privileged_use["$or"]) })
  state         = "ENABLED_WITH_ALL_CLOUDTRAIL_MANAGEMENT_EVENTS"
}

resource "aws_cloudwatch_event_target" "forward" {
  for_each = local.forwarding_regions

  region    = each.key
  rule      = aws_cloudwatch_event_rule.forward[each.key].name
  target_id = "home-region"
  arn       = local.event_bus_arn
  role_arn  = local.forwarder_role_arn
}

resource "aws_sns_topic" "alerts" {
  name = "${local.name_prefix}-alerts"
}

resource "aws_sns_topic_policy" "alerts" {
  arn = aws_sns_topic.alerts.arn
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "EventBridgeOfThisAccount"
        Effect    = "Allow"
        Principal = { Service = "events.amazonaws.com" }
        Action    = "sns:Publish"
        Resource  = local.topic_arn
        Condition = { StringEquals = { "aws:SourceAccount" = var.aws_account_id } }
      },
    ]
  })
}

# AWS sends one confirmation email. Nothing arrives until its link is opened.
resource "aws_sns_topic_subscription" "owner" {
  topic_arn = aws_sns_topic.alerts.arn
  protocol  = "email"
  endpoint  = var.alert_email

  depends_on = [aws_sns_topic_policy.alerts]
}
