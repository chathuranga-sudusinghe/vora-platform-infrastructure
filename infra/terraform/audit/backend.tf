# Copyright 2026 Chathuranga Sudusinghe
# SPDX-License-Identifier: Apache-2.0

# The pipeline passes every setting. They contain the account ID, so they are not
# stored here. See ../pipeline.py.
terraform {
  backend "s3" {}
}
