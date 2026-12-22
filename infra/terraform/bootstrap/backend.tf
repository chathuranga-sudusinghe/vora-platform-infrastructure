# Copyright 2026 Chathuranga Sudusinghe
# SPDX-License-Identifier: Apache-2.0

# This file intentionally declares no backend. A fresh bootstrap uses local
# state because the state bucket does not exist yet. Keep it this way in the
# repository so that any new account can start from it.
#
# Replace it with backend.tf.example only in an isolated checkout operated by
# the Owner, in one of two cases:
#   - Initial migration of new local state to the approved, verified bucket.
#   - Reconnecting a fresh checkout to state that is already in the bucket.
#     This does not migrate anything.
#
# Never commit that change. See README.md for both procedures.
