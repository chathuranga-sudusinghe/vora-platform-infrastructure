# Copyright 2026 Chathuranga Sudusinghe
# SPDX-License-Identifier: Apache-2.0

# All IDs and addresses are synthetic. The mock provider makes no AWS calls.
mock_provider "aws" {
  mock_data "aws_caller_identity" {
    defaults = {
      account_id = "123456789012"
    }
  }

  # Known during planning, so that targets and subscriptions can be checked.
  mock_resource "aws_sns_topic" {
    override_during = plan
    defaults = {
      arn = "arn:aws:sns:ap-south-1:123456789012:vora-platform-alerts"
    }
  }

  # Gives unset filter sizes the value 0 during planning, so they can be checked.
  mock_resource "aws_s3_bucket_lifecycle_configuration" {
    override_during = plan
    defaults        = {}
  }
}

variables {
  aws_account_id = "123456789012"
  alert_email    = "owner@example.com"
}

run "trail_records_every_region" {
  command = plan

  assert {
    condition = (
      aws_cloudtrail.audit.name == "vora-platform-audit" &&
      aws_cloudtrail.audit.is_multi_region_trail &&
      aws_cloudtrail.audit.include_global_service_events &&
      aws_cloudtrail.audit.enable_log_file_validation &&
      aws_cloudtrail.audit.enable_logging &&
      aws_cloudtrail.audit.s3_bucket_name == "vora-audit-logs-123456789012-ap-south-1-an" &&
      length(aws_cloudtrail.audit.event_selector) == 0 &&
      length(aws_cloudtrail.audit.advanced_event_selector) == 0
    )
    error_message = "The trail must log all management events of every Region, with log file validation, to the audit bucket."
  }
}

run "log_bucket_is_protected" {
  command = plan

  assert {
    condition = (
      aws_s3_bucket.audit_logs.bucket == "vora-audit-logs-123456789012-ap-south-1-an" &&
      aws_s3_bucket.audit_logs.bucket_namespace == "account-regional" &&
      aws_s3_bucket.audit_logs.force_destroy == false
    )
    error_message = "The log bucket must have its exact name, use the account namespace and refuse force destruction."
  }

  assert {
    condition = alltrue([
      aws_s3_bucket_public_access_block.audit_logs.block_public_acls,
      aws_s3_bucket_public_access_block.audit_logs.block_public_policy,
      aws_s3_bucket_public_access_block.audit_logs.ignore_public_acls,
      aws_s3_bucket_public_access_block.audit_logs.restrict_public_buckets,
    ])
    error_message = "All S3 public access protections must be enabled."
  }

  assert {
    condition = (
      one(aws_s3_bucket_server_side_encryption_configuration.audit_logs.rule).apply_server_side_encryption_by_default[0].sse_algorithm == "AES256" &&
      aws_s3_bucket_versioning.audit_logs.versioning_configuration[0].status == "Enabled" &&
      aws_s3_bucket_ownership_controls.audit_logs.rule[0].object_ownership == "BucketOwnerEnforced"
    )
    error_message = "The log bucket needs encryption, versioning and bucket-owner ownership."
  }

  assert {
    condition = alltrue([
      for bucket in [
        aws_s3_bucket_versioning.audit_logs.bucket,
        aws_s3_bucket_server_side_encryption_configuration.audit_logs.bucket,
        aws_s3_bucket_public_access_block.audit_logs.bucket,
        aws_s3_bucket_ownership_controls.audit_logs.bucket,
        aws_s3_bucket_policy.audit_logs.bucket,
        aws_s3_bucket_lifecycle_configuration.audit_logs.bucket,
      ] : bucket == aws_s3_bucket.audit_logs.bucket
    ])
    error_message = "Every control must apply to the log bucket."
  }

  # The complete policy, so another reader or a missing denial fails.
  assert {
    condition = jsondecode(aws_s3_bucket_policy.audit_logs.policy) == {
      Version = "2012-10-17"
      Statement = [
        {
          Sid       = "CloudTrailAclCheck"
          Effect    = "Allow"
          Principal = { Service = "cloudtrail.amazonaws.com" }
          Action    = "s3:GetBucketAcl"
          Resource  = "arn:aws:s3:::vora-audit-logs-123456789012-ap-south-1-an"
          Condition = { StringEquals = { "aws:SourceArn" = "arn:aws:cloudtrail:ap-south-1:123456789012:trail/vora-platform-audit" } }
        },
        {
          Sid       = "CloudTrailWrite"
          Effect    = "Allow"
          Principal = { Service = "cloudtrail.amazonaws.com" }
          Action    = "s3:PutObject"
          Resource  = "arn:aws:s3:::vora-audit-logs-123456789012-ap-south-1-an/AWSLogs/123456789012/*"
          Condition = {
            StringEquals = {
              "aws:SourceArn" = "arn:aws:cloudtrail:ap-south-1:123456789012:trail/vora-platform-audit"
              "s3:x-amz-acl"  = "bucket-owner-full-control"
            }
          }
        },
        {
          Sid       = "DenyLogDeletion"
          Effect    = "Deny"
          Principal = "*"
          Action    = ["s3:DeleteObject", "s3:DeleteObjectVersion"]
          Resource  = "arn:aws:s3:::vora-audit-logs-123456789012-ap-south-1-an/*"
        },
        {
          Sid       = "DenyInsecureTransport"
          Effect    = "Deny"
          Principal = "*"
          Action    = "s3:*"
          Resource = [
            "arn:aws:s3:::vora-audit-logs-123456789012-ap-south-1-an",
            "arn:aws:s3:::vora-audit-logs-123456789012-ap-south-1-an/*",
          ]
          Condition = { Bool = { "aws:SecureTransport" = "false" } }
        },
      ]
    }
    error_message = "Only this trail may write, nobody may delete, and every request needs TLS."
  }

  assert {
    condition = (
      length(aws_s3_bucket_lifecycle_configuration.audit_logs.rule) == 1 &&
      aws_s3_bucket_lifecycle_configuration.audit_logs.rule[0].status == "Enabled" &&
      aws_s3_bucket_lifecycle_configuration.audit_logs.rule[0].filter[0].prefix == "" &&
      aws_s3_bucket_lifecycle_configuration.audit_logs.rule[0].expiration[0].days == 365 &&
      aws_s3_bucket_lifecycle_configuration.audit_logs.rule[0].noncurrent_version_expiration[0].noncurrent_days == 30
    )
    error_message = "Log files must stay for a year."
  }
}

run "alerts_cover_the_controls" {
  command = plan

  assert {
    condition = (
      toset(keys(aws_cloudwatch_event_rule.alert)) == toset(["privileged-use", "security-events"]) &&
      toset(keys(aws_cloudwatch_event_target.alert)) == toset(["privileged-use", "security-events"]) &&
      aws_cloudwatch_event_rule.alert["security-events"].name == "vora-platform-security-events" &&
      aws_cloudwatch_event_rule.alert["security-events"].state == "ENABLED" &&
      aws_cloudwatch_event_rule.alert["privileged-use"].name == "vora-platform-privileged-use" &&
      aws_cloudwatch_event_rule.alert["privileged-use"].state == "ENABLED_WITH_ALL_CLOUDTRAIL_MANAGEMENT_EVENTS"
    )
    error_message = "Both alert rules must be on. Role use is a read-only event and needs the wider state."
  }

  assert {
    condition = jsondecode(aws_cloudwatch_event_rule.alert["security-events"].event_pattern) == {
      "$or" = [
        { source = ["aws.iam", "aws.cloudtrail", "aws.events", "aws.sns"] },
        {
          source = ["aws.s3"]
          detail = {
            requestParameters = {
              bucketName = [
                "vora-audit-logs-123456789012-ap-south-1-an",
                "vora-terraform-state-123456789012-ap-south-1-an",
                "vora-terraform-plans-123456789012-ap-south-1-an",
              ]
            }
          }
        },
      ]
    }
    error_message = "Alerts must cover changes to identities, the trail, alerts and the three buckets."
  }

  assert {
    condition = jsondecode(aws_cloudwatch_event_rule.alert["privileged-use"].event_pattern) == {
      "$or" = [
        { detail = { userIdentity = { type = ["Root"], invokedBy = [{ exists = false }] } } },
        {
          source = ["aws.sts"]
          detail = {
            requestParameters = {
              roleArn = [
                "arn:aws:iam::123456789012:role/vora-platform-audit",
                "arn:aws:iam::123456789012:role/vora-platform-deploy",
              ]
            }
          }
        },
      ]
    }
    error_message = "Alerts must cover the root user and both roles that can change AWS."
  }

  assert {
    condition = alltrue([
      for target in aws_cloudwatch_event_target.alert :
      target.arn == "arn:aws:sns:ap-south-1:123456789012:vora-platform-alerts" && length(target.dead_letter_config) == 0
    ])
    error_message = "Alerts must go to the alert topic and nowhere else."
  }
}

run "global_events_reach_the_home_region" {
  command = plan

  assert {
    condition = (
      toset(keys(aws_cloudwatch_event_rule.forward)) == toset(["us-east-1", "us-east-2", "us-west-2"]) &&
      toset(keys(aws_cloudwatch_event_target.forward)) == toset(["us-east-1", "us-east-2", "us-west-2"])
    )
    error_message = "IAM events and root sign-ins are recorded in these three Regions."
  }

  assert {
    condition = alltrue([
      for region, rule in aws_cloudwatch_event_rule.forward :
      rule.region == region &&
      rule.name == "vora-platform-forward-alerts" &&
      rule.state == "ENABLED_WITH_ALL_CLOUDTRAIL_MANAGEMENT_EVENTS" &&
      jsonencode(jsondecode(rule.event_pattern)["$or"]) == jsonencode(concat(
        jsondecode(aws_cloudwatch_event_rule.alert["security-events"].event_pattern)["$or"],
        jsondecode(aws_cloudwatch_event_rule.alert["privileged-use"].event_pattern)["$or"],
      ))
    ])
    error_message = "Every forwarding rule must cover everything that the alert rules match."
  }

  assert {
    condition = alltrue([
      for region, target in aws_cloudwatch_event_target.forward :
      target.region == region &&
      target.rule == "vora-platform-forward-alerts" &&
      target.arn == "arn:aws:events:ap-south-1:123456789012:event-bus/default" &&
      target.role_arn == "arn:aws:iam::123456789012:role/vora-platform-alert-forwarder" &&
      length(target.dead_letter_config) == 0
    ])
    error_message = "Events must go only to the event bus of the home Region."
  }
}

run "home_region_is_not_forwarded_to_itself" {
  command = plan

  variables {
    aws_region = "us-east-1"
  }

  assert {
    condition     = toset(keys(aws_cloudwatch_event_rule.forward)) == toset(["us-east-2", "us-west-2"])
    error_message = "The home Region must not have a forwarding rule."
  }
}

run "topic_is_private" {
  command = plan

  assert {
    condition     = aws_sns_topic.alerts.name == "vora-platform-alerts"
    error_message = "The pipeline roles expect this exact topic name."
  }

  assert {
    condition = jsondecode(aws_sns_topic_policy.alerts.policy) == {
      Version = "2012-10-17"
      Statement = [
        {
          Sid       = "EventBridgeOfThisAccount"
          Effect    = "Allow"
          Principal = { Service = "events.amazonaws.com" }
          Action    = "sns:Publish"
          Resource  = "arn:aws:sns:ap-south-1:123456789012:vora-platform-alerts"
          Condition = { StringEquals = { "aws:SourceAccount" = "123456789012" } }
        },
      ]
    }
    error_message = "Only EventBridge rules of this account may publish through the topic policy, and nobody may subscribe through it."
  }

  assert {
    condition = (
      aws_sns_topic_subscription.owner.protocol == "email" &&
      nonsensitive(aws_sns_topic_subscription.owner.endpoint) == "owner@example.com" &&
      aws_sns_topic_subscription.owner.topic_arn == "arn:aws:sns:ap-south-1:123456789012:vora-platform-alerts"
    )
    error_message = "The Owner must receive the alerts by email."
  }
}

run "rejects_wrong_account" {
  command = plan

  variables {
    aws_account_id = "210987654321"
  }

  expect_failures = [aws_s3_bucket.audit_logs]
}

run "rejects_missing_address" {
  command = plan

  variables {
    alert_email = ""
  }

  expect_failures = [var.alert_email]
}

run "rejects_short_retention" {
  command = plan

  variables {
    log_retention_days = 30
  }

  expect_failures = [var.log_retention_days]
}
