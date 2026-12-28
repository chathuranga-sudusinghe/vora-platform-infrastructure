# Changelog

Notable changes to VORA Platform Infrastructure, newest first. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/). The [versioning policy](docs/roadmap.md#versioning) defines what each version number means.

Each release pull request adds its entry here. [GitHub Releases](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/releases) shows when a version was published.

## [Unreleased]

## [1.0.0] - 2026-12-28

First stable version. The Terraform code, pipeline and workflows are the same as in 0.1.0.

### Added

- This changelog.
- Evidence of the first deployment, with its [limits](docs/evidence/issue-13.md#limits-of-the-first-release-evidence).

### Changed

- Status, security and architecture documents describe the deployed platform.
- The project follows AI Agent Governance Framework v3.4.0.

## [0.1.0] - 2026-12-27

Early release that tested the pipeline in AWS.

### Added

- `bootstrap` stack: storage for Terraform state and plans, GitHub OIDC sign-in, pipeline roles with permission boundaries, and secrets access.
- `audit` stack: CloudTrail trail, protected log storage and email alerts.
- `platform` stack: record of the deployed release.
- Release workflow that needs manual approval before it applies a plan with changes.
- Drift check, scheduled daily, that reports differences and changes no infrastructure.
- Continuous integration with Terraform tests, security scans and secret scans.
- Guides for bootstrap, approval, recovery and return to an earlier version.

[Unreleased]: https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/compare/v0.1.0...v1.0.0
[0.1.0]: https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/releases/tag/v0.1.0
