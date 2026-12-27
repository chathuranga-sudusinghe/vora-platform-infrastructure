# Copyright 2026 Chathuranga Sudusinghe
# SPDX-License-Identifier: Apache-2.0

# Read access to secrets, separated by project and environment. A role can read
# only secrets named <project>/<environment>/<name>, taken from its own tags. A
# role without both tags can read nothing. Session tags replace role tags, so the
# trust policy of such a role must not let callers set these two tags. Whoever can
# tag the role also decides what it can read.
#
# This creates no secret and holds no secret value.
resource "aws_iam_policy" "project_secrets_read" {
  name        = "${local.name_prefix}-project-secrets-read"
  description = "Read secrets of the project and environment named in the role's secrets_project and secrets_environment tags."
  policy      = jsonencode(local.project_secrets_read_policy)
}

locals {
  project_secrets_read_policy = {
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "ReadOwnSecrets"
        Effect = "Allow"
        Action = [
          "secretsmanager:DescribeSecret",
          "secretsmanager:GetSecretValue",
        ]
        Resource = "arn:aws:secretsmanager:${var.aws_region}:${var.aws_account_id}:secret:$${aws:PrincipalTag/secrets_project}/$${aws:PrincipalTag/secrets_environment}/*"
        Condition = {
          Null = {
            "aws:PrincipalTag/secrets_project"     = "false"
            "aws:PrincipalTag/secrets_environment" = "false"
          }
        }
      },
    ]
  }
}
