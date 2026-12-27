# Copyright 2026 Chathuranga Sudusinghe
# SPDX-License-Identifier: Apache-2.0

# Lets the forwarding rules of the audit stack send events from other Regions to
# the home Region. It is here because the pipeline cannot create roles. The trust
# follows the EventBridge guidance against confused deputies:
# https://docs.aws.amazon.com/eventbridge/latest/userguide/cross-service-confused-deputy-prevention.html
resource "aws_iam_role" "alert_forwarder" {
  name        = local.alert_forwarder_name
  description = "Sends security events from other Regions to the event bus of the home Region."

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "ForwardingRules"
        Effect    = "Allow"
        Principal = { Service = "events.amazonaws.com" }
        Action    = "sts:AssumeRole"
        Condition = {
          StringEquals = { "aws:SourceAccount" = var.aws_account_id }
          ArnLike      = { "aws:SourceArn" = "arn:aws:events:*:${var.aws_account_id}:rule/${local.name_prefix}-forward-alerts" }
        }
      },
    ]
  })
}

resource "aws_iam_role_policy" "alert_forwarder" {
  name = local.alert_forwarder_name
  role = aws_iam_role.alert_forwarder.name

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "SendToHomeRegion"
        Effect   = "Allow"
        Action   = "events:PutEvents"
        Resource = local.home_event_bus_arn
      },
    ]
  })
}

locals {
  alert_forwarder_name = "${local.name_prefix}-alert-forwarder"
  home_event_bus_arn   = "arn:aws:events:${var.aws_region}:${var.aws_account_id}:event-bus/default"
}
