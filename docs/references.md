# Reference register

Sources used for project decisions. Unless noted, each entry was checked on 2026-12-22 against the publisher's page. Living documentation has no fixed edition, so recheck it before relying on it for a new decision. Add a new entry when an edition changes and keep the earlier one.

These sources guide the design. No certification or compliance is claimed.

## Governance

Exact pins are kept in the [adoption record](adoption.md#framework-baseline).

| Source | Section used | Purpose |
| --- | --- | --- |
| [Central repository governance](https://github.com/chathuranga-sudusinghe/.github/tree/c9fa06ffd671a35823a057291087fb37ebedd527) v1.4.0, checked 2026-12-27 | `GOVERNANCE.md`, `docs/repository-security.md`, `docs/repository-setup-checklist.md`, `docs/adoption.md` | Solo review policy, citation requirements and activation. In effect since 2026-12-27. |
| [AI Agent Governance Framework](https://github.com/chathuranga-sudusinghe/ai-agent-governance-framework/tree/d54a90d8b6fdc1d82bfae063eee2608a6fc1abc9) v3.4.0, checked 2026-12-28 | `docs/governance-core.md` §§5.2, 6.1, 8.5, 9, 10 and 13, `docs/project-adoption.md` | Agent authority, solo review, writing, citations and migration. §§5.2 and 6.1 support [ADR 0006](decisions/0006-scheduled-drift-detection.md). In effect since 2026-12-28. |
| [AI Agent Governance Framework](https://github.com/chathuranga-sudusinghe/ai-agent-governance-framework/tree/a38ceee57d0f743cd92b96d56c3bad8b0152cc07) v3.3.0, checked 2026-12-27 | `docs/governance-core.md` §§5.2, 6.1, 8.5, 9 and 13, `docs/project-adoption.md` | Agent authority, solo review, citations and migration. §§5.2 and 6.1 supported [ADR 0006](decisions/0006-scheduled-drift-detection.md). In effect from 2026-12-27 until superseded on 2026-12-28. |
| Central repository governance v1.2.0, superseded 2026-12-27 | `GOVERNANCE.md`, `docs/repository-security.md`, `docs/repository-setup-checklist.md`, `docs/intellectual-property.md` | Review, protection, publication and licensing |
| AI Agent Governance Framework v3.2.0, superseded 2026-12-27 | `docs/governance-core.md`, `docs/project-adoption.md`, `docs/ai-tool-governance.md` | Agent authority, safeguards and adoption |
| AI/ML Engineering Framework v3.0.0 | `framework/profiles.md`, `docs/project-adoption.md` | Voluntary lifecycle and verification methods |
| VORA Company Operating System | Not reviewed for this record | Private company authority. Applicable clauses are pending. |

## Standards and frameworks

| Source | Edition and status | Use | Limits |
| --- | --- | --- | --- |
| ISO/IEC 27001:2022, ISO/IEC | With [Amendment 1:2024](https://www.iso.org/standard/88435.html). Published. | Information security management context | Status taken from search results because the ISO site blocks automated reading. The standard's text was not reviewed. |
| [Cybersecurity Framework](https://www.nist.gov/cyberframework), NIST | 2.0. Final. | Organizing security outcomes: Govern, Identify, Protect, Detect, Respond, Recover | Voluntary |
| [SP 800-218 SSDF](https://csrc.nist.gov/pubs/sp/800/218/final), NIST | 1.1, February 2022. Final. | Secure development practices | [Revision 1](https://csrc.nist.gov/projects/ssdf/publications) (SSDF 1.2) is a draft and is not adopted |
| [AWS Foundations Benchmark](https://www.cisecurity.org/benchmark/amazon-web-services), CIS | 7.1.0, announced in the [November 2026 update](https://www.cisecurity.org/insights/blog/cis-benchmarks-november-2026-update). Published. | Account baseline | Version confirmed on the CIS site on 2026-12-22. This corrects an earlier 7.0.0 entry taken from search results. Controls not yet reviewed. [Security Hub documentation](https://docs.aws.amazon.com/securityhub/latest/userguide/cis-aws-foundations-benchmark.html) listed support up to 5.0.0. |
| [SP 800-61 Revision 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final), NIST | April 2025. Final. | Incident response structure | Catalogue page only. Full text not reviewed. |
| [Semantic Versioning](https://semver.org/) | 2.0.0 | Release numbering and compatibility | Requires a declared public API. See the [roadmap](roadmap.md#versioning). |
| [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) | 1.1.0 | Format of the [changelog](../CHANGELOG.md) | Each release pull request adds its entry |
| [SLSA](https://slsa.dev/spec/v1.2/), OpenSSF | 1.2 | Future build provenance | No level is claimed |

## AWS

| Source | Edition or section | Use |
| --- | --- | --- |
| [Well-Architected Framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html) | Last updated 16 November 2026 | Architecture review |
| [IAM security best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html) | Temporary credentials for people and workloads | Identity design |
| [Permissions boundaries](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html), AWS, checked 2026-12-27 | Maximum permissions of a role | Limits for pipeline roles in [ADR 0004](decisions/0004-identity-and-secrets.md) and [security](security.md) |
| [IAM OIDC providers](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_providers_create_oidc.html) | Audience claim | GitHub federation |
| [Secrets Manager best practices](https://docs.aws.amazon.com/secretsmanager/latest/userguide/best-practices.html) | Access limits, rotation, monitoring | Secrets design |
| [CloudTrail data events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-data-events-with-cloudtrail.html) | S3 object events. Checked 2026-12-27. | Option for the accepted finding AWS-0089 in the [adoption record](adoption.md#accepted-scan-findings) |
| [CloudTrail security best practices](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/best-practices-security.html) | Log file validation, dedicated log bucket | Audit design |
| [AWS Budgets](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html) | Monthly cost budgets, actual and forecast alerts. Checked 2026-12-27. The 2026-12-22 check covered page availability only. | [Account controls](architecture.md#account-controls-managed-by-hand) |
| [Free Tier plans](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html) | Plan expiry and automatic upgrade | Free Plan accounts close when the plan expires. Joining AWS Organizations upgrades the account to a paid plan. |
| [S3 bucket namespaces](https://docs.aws.amazon.com/AmazonS3/latest/userguide/gpbucketnamespaces.html) | Account regional namespace | State bucket naming. AWS provider 6.75.0 documents `bucket_namespace` for [S3 buckets](https://github.com/hashicorp/terraform-provider-aws/blob/v6.75.0/website/docs/r/s3_bucket.html.markdown). |

## Terraform

| Source | Section | Use |
| --- | --- | --- |
| [S3 backend](https://developer.hashicorp.com/terraform/language/backend/s3) | State locking, permissions | S3 lock files. DynamoDB locking is deprecated. |
| [Module sources](https://developer.hashicorp.com/terraform/language/modules/configuration) | Git `ref` with a commit SHA | Pinned module reuse |
| [Style guide](https://developer.hashicorp.com/terraform/language/style) | Formatting | Code conventions |
| [Tests](https://developer.hashicorp.com/terraform/language/tests) | Test files | Offline module tests |
| [Plan command](https://developer.hashicorp.com/terraform/cli/commands/plan) | `-detailed-exitcode`, `-refresh-only`, saved plans | Drift checks. Saved plans can contain sensitive data. |
| [Sensitive data](https://developer.hashicorp.com/terraform/language/manage-sensitive-data) | Ephemeral values, write-only arguments | Keeping secrets out of state. The [secret version resource](https://github.com/hashicorp/terraform-provider-aws/blob/v6.75.0/website/docs/r/secretsmanager_secret_version.html.markdown) documents write-only values for Terraform 1.11 and later. |
| [Providers within modules](https://developer.hashicorp.com/terraform/language/modules/develop/providers) | Provider configuration passed by the caller | Reuse across accounts and regions |

### Bootstrap implementation (Issue #4)

Checked on 2026-12-22 for the [bootstrap stack](../infra/terraform/bootstrap/README.md).

| Source | Section | Use |
| --- | --- | --- |
| [S3 bucket namespaces](https://docs.aws.amazon.com/AmazonS3/latest/userguide/gpbucketnamespaces.html) and [naming rules](https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucketnamingrules.html), AWS | Account regional naming convention, unsupported Regions, length and reserved prefixes | Bucket name and input validation |
| [S3 security best practices](https://docs.aws.amazon.com/AmazonS3/latest/userguide/security-best-practices.html), AWS | Encryption in transit, versioning | TLS-only policy and state recovery |
| [AWS provider changelog](https://github.com/hashicorp/terraform-provider-aws/blob/v6.75.0/CHANGELOG.md), HashiCorp | 6.37.0, and breaking changes from 6.65.0 to 6.75.0 | `bucket_namespace` requires 6.37.0 or later. Dependency review. |
| [AWS provider configuration](https://github.com/hashicorp/terraform-provider-aws/blob/v6.75.0/website/docs/index.html.markdown), HashiCorp | `allowed_account_ids`, `skip_region_validation` | Account safeguard and Region checks |
| [S3 backend](https://developer.hashicorp.com/terraform/language/backend/s3), HashiCorp | `use_lockfile`, `allowed_account_ids`, workspaces | Remote state settings |
| [Backend configuration](https://developer.hashicorp.com/terraform/language/backend), HashiCorp | Partial configuration, changing backends | Separate settings file and state migration |
| [Terraform 1.11 changelog](https://github.com/hashicorp/terraform/blob/v1.11/CHANGELOG.md), HashiCorp | S3 native state locking | Locking became generally available in 1.11 |
| [Test mocks](https://developer.hashicorp.com/terraform/language/tests/mocking) and [expected failures](https://developer.hashicorp.com/terraform/language/tests#expecting-failures), HashiCorp | Mock providers, `expect_failures` | Credential-free and invalid-input tests |
| [PutBucketVersioning](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutBucketVersioning.html), AWS | Wait after first enabling versioning | 15-minute wait before migration |
| [Restoring previous versions](https://docs.aws.amazon.com/AmazonS3/latest/userguide/RestoringPreviousVersions.html) and [bucket owner condition](https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucket-owner-condition.html), AWS | Copying an earlier version, expected owner | Restore drill and bucket checks |
| [AWS CLI pagination](https://docs.aws.amazon.com/cli/latest/userguide/cli-usage-pagination.html), AWS | Automatic pagination, `NextToken` | Complete version listings in the bootstrap runbook |
| [Delete markers](https://docs.aws.amazon.com/AmazonS3/latest/userguide/DeleteMarker.html), AWS | Delete markers in versioned buckets | State key and lock key checks in the bootstrap runbook |
| [Regions in your account](https://docs.aws.amazon.com/accounts/latest/reference/manage-acct-regions.html), AWS | Default and opt-in Regions | Limits of Region validation |
| [Init](https://developer.hashicorp.com/terraform/cli/commands/init), [state pull](https://developer.hashicorp.com/terraform/cli/commands/state/pull) and [state push](https://developer.hashicorp.com/terraform/cli/commands/state/push) commands, HashiCorp | `-migrate-state`, `-reconfigure`, lineage and serial checks | State migration and reconciliation |
| [Terraform 1.17.3 backend metadata source](https://github.com/hashicorp/terraform/blob/v1.17.3/internal/command/workdir/backend_state.go), HashiCorp | `BackendStateFile`, format version 3 | Backend metadata check in the bootstrap runbook. Internal format, so recheck it for each new Terraform release. |
| [Console command](https://developer.hashicorp.com/terraform/cli/commands/console), HashiCorp | State lock | Earlier lock contention check. Replaced on 2026-12-27, see [below](#aws-bootstrap-issue-13). |
| [Lifecycle](https://developer.hashicorp.com/terraform/language/meta-arguments/lifecycle), HashiCorp | `prevent_destroy` | Limits of deletion protection |
| [Dependency lock file](https://developer.hashicorp.com/terraform/language/files/dependency-lock), HashiCorp | Version selection and checksums | Provider upgrade |
| Terraform releases [1.11.0](https://github.com/hashicorp/terraform/releases/tag/v1.11.0) and [1.17.3](https://github.com/hashicorp/terraform/releases/tag/v1.17.3), HashiCorp | S3 native locking, current stable release | Minimum and validated CLI versions |
| AWS provider releases [6.37.0](https://github.com/hashicorp/terraform-provider-aws/releases/tag/v6.37.0) and [6.75.0](https://github.com/hashicorp/terraform-provider-aws/releases/tag/v6.75.0), HashiCorp | `bucket_namespace`, current stable release | Minimum and locked provider versions |

### Pipeline identity and account access (Issue #13)

Checked on 2026-12-27 for the [bootstrap stack](../infra/terraform/bootstrap/README.md).

| Source | Section | Use |
| --- | --- | --- |
| [OpenID Connect reference](https://docs.github.com/en/actions/reference/security/oidc), GitHub | Immutable subject claims | Subject with owner and repository IDs. It applies here because the repository was created after 15 July 2026. |
| [S3 backend](https://developer.hashicorp.com/terraform/language/backend/s3), HashiCorp | S3 bucket permissions | State, lock and listing permissions of the pipeline roles |
| [S3 backend source, 1.17.3](https://github.com/hashicorp/terraform/blob/v1.17.3/internal/backend/remote-state/s3/backend_state.go), HashiCorp | `Workspaces` | A denied workspace listing gives only a warning with the default prefix, so the roles do not need it |
| [HeadObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_HeadObject.html), AWS | Permissions | A missing object gives 404 only with `s3:ListBucket`. The first plan needs this. |
| [Lifecycle rules](https://docs.aws.amazon.com/AmazonS3/latest/userguide/intro-lifecycle-rules.html), AWS | Number of days, noncurrent versions | When saved plans can expire |
| [Expiring objects](https://docs.aws.amazon.com/AmazonS3/latest/userguide/lifecycle-expire-general-considerations.html), AWS | Asynchronous removal | Expiry is not an exact deletion time |
| [Policy variables](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_variables.html), AWS | Tags as policy variables, `Resource` element | Secrets separated by role tags |
| [Permissions boundaries](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html), AWS | Resource-based policies, role session, [evaluation](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html#access_policies_boundaries-eval-logic) | Why the boundary uses explicit denials, and what an implicit denial covers |
| [Session tags](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_session-tags.html), AWS | Session tags override role tags | Trust policy rule for roles that read secrets |
| [IAM quotas](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_iam-quotas.html), AWS | Managed policy size | The boundary must stay within 6,144 characters |
| Service authorization for [S3](https://docs.aws.amazon.com/service-authorization/latest/reference/list_amazons3.html) and [Systems Manager](https://docs.aws.amazon.com/service-authorization/latest/reference/list_awssystemsmanager.html), AWS | Actions | Action names in the role policies |
| [EventBridge and CloudTrail](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-service-event-cloudtrail.html), AWS | Events delivered via CloudTrail | The audit trail comes before the pipeline |
| [Parameter resource source, 6.75.0](https://github.com/hashicorp/terraform-provider-aws/blob/v6.75.0/internal/service/ssm/parameter.go), HashiCorp | API calls | Actions that Terraform needs for the release record |
| [Systems Manager pricing](https://aws.amazon.com/systems-manager/pricing/), AWS, checked 2026-12-27 | Parameter Store | Standard parameters have no additional charge |
| [OIDC provider resource](https://github.com/hashicorp/terraform-provider-aws/blob/v6.75.0/website/docs/r/iam_openid_connect_provider.html.markdown), HashiCorp | `thumbprint_list` | AWS uses its own trusted authorities for GitHub, so no thumbprint is set |
| [Free Tier plans](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html), AWS | Automatic upgrade | Joining AWS Organizations ends the Free Plan |
| [Cost Anomaly Detection](https://docs.aws.amazon.com/cost-management/latest/userguide/manage-ad.html), AWS | Page availability only | [Account controls](architecture.md#account-controls-managed-by-hand) |
| [Cost allocation tags](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/activating-tags.html), AWS | Page availability only | Tag activation after the first deployment |

### Release pipeline (Issue #13)

Checked on 2026-12-27 for the [audit](../infra/terraform/audit/) and [platform](../infra/terraform/platform/) stacks and the [release](../.github/workflows/release.yml) and [drift](../.github/workflows/drift.yml) workflows.

| Source | Section | Use |
| --- | --- | --- |
| [Console sign-in events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-aws-console-sign-in-events.html), AWS | Root user, Regions | Regions with a rule that forwards alerts |
| [Bucket policy for CloudTrail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/create-s3-bucket-policy-for-cloudtrail.html), AWS | Policy with `aws:SourceArn` | Log bucket policy |
| [GetTrailStatus](https://docs.aws.amazon.com/awscloudtrail/latest/APIReference/API_GetTrailStatus.html) and [log file delivery](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/get-and-view-cloudtrail-log-files.html), AWS | Response fields, delivery about every five minutes | Log delivery check |
| [Event history](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html) and [CloudTrail pricing](https://aws.amazon.com/cloudtrail/pricing/), AWS | 90 days, first copy of management events | Events before the trail exists, and cost |
| [EventBridge and CloudTrail](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-service-event-cloudtrail.html), AWS | Read-only management events, rule states | Alerts for role use |
| [Cross-Region events](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-cross-region.html) and [bus to bus](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-bus-to-bus.html), AWS | Targets in another Region, role | Forwarding alerts to the home Region |
| [Confused deputy prevention](https://docs.aws.amazon.com/eventbridge/latest/userguide/cross-service-confused-deputy-prevention.html), AWS | `aws:SourceArn`, `aws:SourceAccount` | Trust of the forwarder role |
| [EventBridge condition keys](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-use-conditions.html) and [pattern operators](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-create-pattern-operators.html), AWS | `events:TargetArn`, `$or`, `exists` | Limits on alert targets, and event patterns |
| [SNS access policies](https://docs.aws.amazon.com/sns/latest/dg/sns-access-policy-use-cases.html) and [Subscribe](https://docs.aws.amazon.com/sns/latest/api/API_Subscribe.html), AWS | `aws:SourceAccount`, confirmation token | Topic policy, and two days to confirm the address |
| [Publish](https://docs.aws.amazon.com/sns/latest/api/API_Publish.html), AWS | Message size, subject | Full plan in the approval message |
| [GetTopicAttributes](https://docs.aws.amazon.com/sns/latest/api/API_GetTopicAttributes.html) and [deleting a subscription](https://docs.aws.amazon.com/sns/latest/dg/sns-delete-subscription-topic.html), AWS | Number of subscriptions, removal of unconfirmed ones | Check for a second subscription, and the expired confirmation |
| [Errors during apply](https://developer.hashicorp.com/terraform/tutorials/cli/apply), HashiCorp | No automatic rollback of a partial apply | Fix forward or publish a release that reverts the change |
| [Plan for unsuccessful changes](https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/ops_mit_deploy_risks_plan_for_unsucessful_changes.html), AWS Well-Architected OPS06-BP01 | Documented plan to revert or fix forward | Guide for returning to an earlier version |
| [Avoiding fallback in distributed systems](https://aws.amazon.com/builders-library/avoiding-fallback-in-distributed-systems/), Amazon Builders' Library | Alternatives to fallback | Retries, and no second way of deploying |
| [`force-unlock`](https://developer.hashicorp.com/terraform/cli/commands/force-unlock) and [`untaint`](https://developer.hashicorp.com/terraform/cli/commands/untaint), HashiCorp | Effect on state and resources | Recovery of an interrupted release |
| [GetSubscriptionAttributes](https://docs.aws.amazon.com/sns/latest/api/API_GetSubscriptionAttributes.html), AWS | `PendingConfirmation` | Check of the Owner's own subscription |
| [SNS key management](https://docs.aws.amazon.com/sns/latest/dg/sns-key-management.html) and [KMS concepts](https://docs.aws.amazon.com/kms/latest/developerguide/concepts.html), AWS | Key policy for event sources, AWS-managed keys | Accepted finding on the alert topic |
| [S3 versioning](https://docs.aws.amazon.com/AmazonS3/latest/userguide/versioning-workflows.html), AWS | Version IDs | Approval bound to one object version |
| [Sign-up experiences](https://docs.aws.amazon.com/accounts/latest/reference/supported-services-sign-up-new.html), AWS | Multi-Region and cross-Region features | Account prerequisite |
| [Passing a role](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_passrole.html) and [policy simulator](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_testing-policies.html), AWS | `iam:PassRole`, testing policies | Audit role, and denied-access checks |
| Service authorization for [CloudTrail](https://docs.aws.amazon.com/service-authorization/latest/reference/list_awscloudtrail.html), [EventBridge](https://docs.aws.amazon.com/service-authorization/latest/reference/list_amazoneventbridge.html) and [SNS](https://docs.aws.amazon.com/service-authorization/latest/reference/list_amazonsns.html), AWS | Actions, resources, condition keys | Audit role policy |
| [Enhanced Region support](https://github.com/hashicorp/terraform-provider-aws/blob/v6.75.0/website/docs/guides/enhanced-region-support.html.markdown), HashiCorp | `region` argument | Alert rules in other Regions without extra provider blocks |
| [Sign-in action source](https://github.com/aws-actions/configure-aws-credentials/blob/789683517d297d8e6dae7a179e3ab5483a61a739/src/helpers.ts), 6.3.3 | Outputs and masking | What GitHub masks |
| AWS provider source for [trails](https://github.com/hashicorp/terraform-provider-aws/blob/v6.75.0/internal/service/cloudtrail/trail.go), HashiCorp | API calls | Actions that Terraform needs |
| [Managing environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) and [limits](https://docs.github.com/en/actions/reference/limits), GitHub | Automatic creation, administrator bypass, approval time | Environments are protected before the roles exist |
| REST API for [environments](https://docs.github.com/en/rest/deployments/environments) and [branch policies](https://docs.github.com/en/rest/deployments/branch-policies), GitHub | Reviewers, branch and tag rules | Setup commands |
| [Contexts](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts), GitHub | `jobs.<job_id>.name` | Plan code in the name of the waiting job |
| [Scheduled workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule), GitHub | Default branch, 60 days without activity | Drift check |
| [Reusing workflow configurations](https://docs.github.com/en/actions/reference/workflows-and-actions/reusing-workflow-configurations), GitHub | YAML anchors | Shared steps in the release workflow |

### AWS bootstrap (Issue #13)

Checked on 2026-12-27 for the corrected [bootstrap guide](../infra/terraform/bootstrap/README.md).

| Source | Section | Use |
| --- | --- | --- |
| Terraform 1.17.3 source of the [console arguments](https://github.com/hashicorp/terraform/blob/v1.17.3/internal/command/arguments/console.go), the [console command](https://github.com/hashicorp/terraform/blob/v1.17.3/internal/command/console.go) and the [backend operation](https://github.com/hashicorp/terraform/blob/v1.17.3/internal/command/meta_backend.go), HashiCorp | `ParseConsole`, `Operation` | The console never turns locking on, although its documentation says that it holds the lock. The lock test uses two plans instead. |
| [OpenTofu issue 4931](https://github.com/opentofu/opentofu/issues/4931), OpenTofu | Report | A migrated state can get a new lineage and serial. It concerns a related tool, not Terraform. No HashiCorp source for this was found, so the guide relies on the result observed in AWS. |
| [SimulatePrincipalPolicy](https://docs.aws.amazon.com/IAM/latest/APIReference/API_SimulatePrincipalPolicy.html), AWS | Permissions boundary | Denied-access checks |
| [Repositories API](https://docs.github.com/en/rest/repos/repos#enable-immutable-releases), GitHub | Immutable releases | Turning the setting on and reading it back |

## Licensing

| Source | Edition or section | Use |
| --- | --- | --- |
| [Apache License](https://www.apache.org/licenses/LICENSE-2.0.txt), Apache Software Foundation | 2.0, January 2004 | Project [license](../LICENSE), copied without changes |
| [Applying the license](https://www.apache.org/legal/apply-license.html), Apache Software Foundation | `NOTICE` and source headers | [NOTICE](../NOTICE) and file headers. The short SPDX form is used in place of the full header. |
| [Terraform license](https://github.com/hashicorp/terraform/blob/v1.17.3/LICENSE) and [AWS provider license](https://github.com/hashicorp/terraform-provider-aws/blob/v6.75.0/LICENSE) | Business Source License 1.1 and Mozilla Public License 2.0 | Tools used by the project. This repository does not distribute them. |

## GitHub

| Source | Section | Use |
| --- | --- | --- |
| [Deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) | Required reviewers, deployment tags | Approval gate. Available only for public repositories on the Free, Pro and Team plans. |
| [OpenID Connect](https://docs.github.com/en/actions/reference/security/oidc) | Immutable subject claims | Repositories created after 15 July 2026 include owner and repository IDs in the subject |
| [OIDC in AWS](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws) | Identity provider audience, trust policy conditions. Checked 2026-12-27. | `sts.amazonaws.com` audience in [security](security.md#identity-and-access), and role trust |
| [OIDC with reusable workflows](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-with-reusable-workflows) | Token claims | Trust for shared workflows |
| [Reviewing deployments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/review-deployments) | Bypassing protection rules | Disabling administrator bypass |
| [Workflow concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency) | Concurrency groups | One deployment at a time |
| [Secure use](https://docs.github.com/en/actions/reference/security/secure-use) | Untrusted pull requests, privileged triggers | Workflow hardening |
| [Reusable workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows) | Location and inputs | Shared delivery workflows |
| [Workflow events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) | `release`, `GITHUB_TOKEN` limits | Release-triggered deployment |
| [Immutable releases](https://docs.github.com/en/code-security/concepts/supply-chain-security/immutable-releases) | Tag and asset protection, attestation | Release integrity |

### Continuous integration (Issue #6)

Checked on 2026-12-22 for the [CI workflow](../.github/workflows/ci.yml).

| Source | Section | Use |
| --- | --- | --- |
| [Troubleshooting required status checks](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/collaborating-on-repositories-with-code-quality-features/troubleshooting-required-status-checks), GitHub | Skipped checks, eligible events, seven-day limit | Quality gate that always runs, and no path filters |
| [Available rules for rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets), GitHub | Required status checks, strict and loose | Branch protection settings |
| [Re-running workflows and jobs](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/re-run-workflows-and-jobs), GitHub | A re-run keeps the original commit. Re-running failed jobs keeps the results of successful jobs. | New run after the target branch moves, and a full re-run in the [recovery steps](../infra/terraform/bootstrap/README.md#recover-an-interrupted-release) |
| [Contexts](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts), GitHub | Contexts available in job names | Separate check names for pushes and pull requests |
| [Runner images](https://github.com/actions/runner-images), GitHub | Ubuntu 24.04 label | Fixed runner version. Its preinstalled tools still change. |
| [Trivy misconfiguration checks](https://github.com/aquasecurity/trivy/blob/v0.77.0/docs/guide/scanner/misconfiguration/check/builtin.md) and [filtering](https://github.com/aquasecurity/trivy/blob/v0.77.0/docs/guide/configuration/filtering.md), Aqua Security | Embedded checks, `.trivyignore.yaml` | Repeatable scans and exceptions with an expiry date |
| [Trivy advisory GHSA-69fq-xp46-6x23](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23), Aqua Security | March 2026 supply chain compromise | Attackers replaced release files and action tags. CI therefore avoids the Trivy action and pins a later, immutable release by digest. |
| [Gitleaks](https://github.com/gitleaks/gitleaks/blob/v8.30.1/README.md) | `git` and `dir` commands, redaction | Secret scan |
| [actionlint usage](https://github.com/rhysd/actionlint/blob/v1.7.12/docs/usage.md) | ShellCheck integration | Workflow lint |

### Terraform test evidence (Issue #7)

Checked on 2026-12-23 for the Terraform job and the quality gate in the [CI workflow](../.github/workflows/ci.yml), the [CI scripts](../tests/ci/terraform_checks.py) and the [provider cache](../infra/terraform/README.md#provider-cache).

| Source | Section | Use |
| --- | --- | --- |
| [Test command](https://developer.hashicorp.com/terraform/cli/commands/test), HashiCorp | `-json`, `-test-directory` | Machine-readable results. The page does not describe the message fields, so they were read from the source below. |
| Terraform test view, [1.11.0](https://github.com/hashicorp/terraform/blob/v1.11.0/internal/command/views/test.go) and [1.17.3](https://github.com/hashicorp/terraform/blob/v1.17.3/internal/command/views/test.go), and its message types, [1.11.0](https://github.com/hashicorp/terraform/blob/v1.11.0/internal/command/views/json/test.go) and [1.17.3](https://github.com/hashicorp/terraform/blob/v1.17.3/internal/command/views/json/test.go), HashiCorp | `test_abstract`, `test_run`, `test_summary` | The fields CI reads are the same in both releases. Recheck them for each new Terraform release. |
| Terraform test progress, [1.11.0](https://github.com/hashicorp/terraform/blob/v1.11.0/internal/moduletest/progress.go) and [1.17.3](https://github.com/hashicorp/terraform/blob/v1.17.3/internal/moduletest/progress.go), HashiCorp | `Progress` | The values are `starting`, `running`, `teardown` and `complete` in both releases. The test view writes `running` only for runs, and a status only for completed results. |
| Terraform file discovery, [1.11.0](https://github.com/hashicorp/terraform/blob/v1.11.0/internal/configs/parser_config_dir.go) and [1.17.3](https://github.com/hashicorp/terraform/blob/v1.17.3/internal/configs/parser_file_matcher.go), HashiCorp | Test file matching | Test files are read from the stack directory and `tests/`, not from subdirectories |
| [Terraform issue 36442](https://github.com/hashicorp/terraform/issues/36442) | Report and maintainer replies. Closed. | Reports "Success! 0 passed" when no test file is found. Supporting evidence only. The behavior was reproduced locally with 1.11.0 and 1.17.3. |
| [Init command](https://developer.hashicorp.com/terraform/cli/commands/init) and [dependency lock file](https://developer.hashicorp.com/terraform/language/files/dependency-lock), HashiCorp | `-lockfile=readonly`, lock file scope | Provider checksums are verified and the lock file is not changed. It belongs to the root module of a configuration. |
| [Contexts](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts) and [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax), GitHub | `needs.<job_id>.result`, `jobs.<job_id>.needs` | Results are `success`, `failure`, `cancelled` or `skipped`. The gate accepts only `success`. |
| [CLI configuration file](https://developer.hashicorp.com/terraform/cli/config/config-file), HashiCorp | Provider plugin cache | One shared provider copy, linked where possible and checked against the lock file. Parallel `init` runs are not supported, and `plugin_cache_may_break_dependency_lock_file` stays off. |
| The same page | Locations, implied local mirrors, development overrides | `TF_CLI_CONFIG_FILE` selects the file. `dev_overrides` turn off version and checksum checks. An explicit `provider_installation` block replaces the implied mirrors. |
| Terraform CLI configuration loading, [1.11.0](https://github.com/hashicorp/terraform/blob/v1.11.0/internal/command/cliconfig/cliconfig.go) and [1.17.3](https://github.com/hashicorp/terraform/blob/v1.17.3/internal/command/cliconfig/cliconfig.go), HashiCorp | `LoadConfig` | With `TF_CLI_CONFIG_FILE` set, Terraform does not read `~/.terraformrc` or the `*.tfrc` files in `~/.terraform.d`. An invalid file gives only a warning, which was reproduced with both versions. |
| [Contexts](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts#runner-context), GitHub | `runner.temp` | The runner empties this folder at the start and end of each job |
| [fcntl](https://docs.python.org/3.12/library/fcntl.html#fcntl.flock), Python Software Foundation | `flock` | The lock is on the cache folder itself, so it needs no extra file. The regression tests show that a second run waits. |
| [Workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax), GitHub | Custom shell | The gate script runs with Python, so the regression tests can run the same text |
| [`git ls-files`](https://git-scm.com/docs/git-ls-files), Git | Default output, `-z`, `--others`, `--exclude-standard` | Lists tracked files, and new files that no `.gitignore` file, `.git/info/exclude` or global Git ignore file covers |
| [`git check-ignore`](https://git-scm.com/docs/git-check-ignore) and [gitignore](https://git-scm.com/docs/gitignore), Git | `--verbose`, order of precedence | Shows the file and rule that decide. `--verbose` also reports rules that start with `!`, so a match alone does not prove that a path is ignored. |
| [json](https://docs.python.org/3/library/json.html#standard-compliance-and-interoperability), Python Software Foundation | Standard compliance, `parse_constant` | Python accepts `NaN`, infinite numbers and repeated names by default, so the script rejects them |
| [unittest](https://docs.python.org/3.12/library/unittest.html), Python Software Foundation | Python 3.12 | Regression tests without another dependency |
| [Terraform block](https://developer.hashicorp.com/terraform/language/block/terraform) and [version constraints](https://developer.hashicorp.com/terraform/language/expressions/version-constraints), HashiCorp | `required_version`, `required_providers`, module versions | The root module and every child module can limit versions, and all limits apply. This supports [independent project versions](architecture.md#versions-and-releases). |
| [Reuse workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows), GitHub | `workflow_call`, inputs | Basis for a future enhancement. Not implemented. |
| [Terraform 1.11.0 checksums](https://releases.hashicorp.com/terraform/1.11.0/terraform_1.11.0_SHA256SUMS), HashiCorp | `linux_amd64` archive | The pinned digest matches the list, and the list has a valid HashiCorp signature |

## Tool versions

Observed as the latest stable releases on 2026-12-22, except Terraform 1.11.0, which is the minimum version. The [CI workflow](../.github/workflows/ci.yml) holds the SHA-256 digest of every tool it downloads. The digests come from the publisher's release page or checksum file.

| Tool | Latest release | In the repository now |
| --- | --- | --- |
| [Terraform](https://github.com/hashicorp/terraform/releases/tag/v1.17.3) | 1.17.3 | `>= 1.11, < 2.0`. CI runs 1.11.0 and 1.17.3. |
| [AWS provider](https://github.com/hashicorp/terraform-provider-aws/releases/tag/v6.75.0) | 6.75.0 | `~> 6.37`, locked at 6.75.0 |
| [configure-aws-credentials](https://github.com/aws-actions/configure-aws-credentials/releases/tag/v6.3.3) | 6.3.3 | Release and drift workflows, pinned to `789683517d297d8e6dae7a179e3ab5483a61a739`, the commit shown on the tag page |
| [actions/checkout](https://github.com/actions/checkout/releases/tag/v7.0.1) | 7.0.1 | Pinned to `3d3c42e5aac5ba805825da76410c181273ba90b1`, the commit shown on the release page |
| [actionlint](https://github.com/rhysd/actionlint/releases/tag/v1.7.12) | 1.7.12 | CI, workflow lint |
| [ShellCheck](https://github.com/koalaman/shellcheck/releases/tag/v0.12.0) | 0.12.0 | CI, scripts inside workflows |
| [Gitleaks](https://github.com/gitleaks/gitleaks/releases/tag/v8.30.1) | 8.30.1 | CI, secret scan |
| [Trivy](https://github.com/aquasecurity/trivy/releases/tag/v0.77.0) | 0.77.0 | CI, Terraform security scan |

GitHub Actions and tool versions have no automatic updates. Check for new releases, and update the version and digest together, in a reviewed change. CI downloads these tools, and the repository does not distribute them.

### Local development tools

These versions were verified on the Owner's computer and recorded in [Issue #6](https://github.com/chathuranga-sudusinghe/vora-platform-infrastructure/issues/6). On 2026-12-23 the installed versions were checked again, except the AWS CLI and Python 3.15.2. They describe one working environment. They are not minimum versions, and other projects can use their own.

| Tool | Verified version | Used for | Check the version |
| --- | --- | --- | --- |
| [Terraform](https://developer.hashicorp.com/terraform/install) | 1.17.3 | Formatting, validation and mock tests | `terraform version` |
| [Git](https://git-scm.com/) | 2.43.0 | Version control and finding Terraform files | `git --version` |
| [GitHub CLI](https://cli.github.com/) | 2.45.0 | Issues, pull requests and check results | `gh --version` |
| [AWS CLI](https://docs.aws.amazon.com/cli/) | 2.35.23 | Owner-run bootstrap only. The offline checks do not need it. | `aws --version` |
| [Python](https://www.python.org/) | 3.12.3 and 3.15.2 | CI scripts, regression tests and runbook tests. No extra packages. | `python3 --version` |
| [Trivy](https://github.com/aquasecurity/trivy) | 0.77.0 | Terraform security scan | `trivy --version` |
| [Gitleaks](https://github.com/gitleaks/gitleaks) | 8.30.1 | Secret scan | `gitleaks version` |
| [actionlint](https://github.com/rhysd/actionlint) | 1.7.12 | Workflow lint | `actionlint -version` |
| [ShellCheck](https://github.com/koalaman/shellcheck) | 0.12.0 | Shell scripts inside workflows | `shellcheck --version` |

- **Install:** use an official package repository or a verified official release. For a downloaded file, compare its checksum with the one the publisher provides.
- **Upgrade:** change one tool at a time, check its version, and run the [local checks](../infra/terraform/README.md#checks) again. If CI uses the tool, update its version and digest in the workflow in the same reviewed change.
- **Terraform 1.11.0:** CI tests this minimum version. A local copy is needed only to repeat that test.

## Roadmap sources

Consulted for direction only. Review the relevant sections when a release is approved.

| Source | Edition or evidence | Roadmap use |
| --- | --- | --- |
| [Organizing Your AWS Environment Using Multiple Accounts](https://docs.aws.amazon.com/whitepapers/latest/organizing-your-aws-environment/organizing-your-aws-environment.html) | 30 April 2025 | Multi-account architecture |
| [VPC security best practices](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-best-practices.html) | Flow Logs | Networking |
| [EKS Kubernetes version lifecycle](https://docs.aws.amazon.com/eks/latest/userguide/kubernetes-versions.html) | Standard and extended support | EKS upgrades. Upstream minor versions arrive about every four months. |
| [EKS best practices guide](https://docs.aws.amazon.com/eks/latest/best-practices/introduction.html) | Page availability only | EKS |
| [Pod Security Standards](https://kubernetes.io/docs/concepts/security/pod-security-standards/), Kubernetes | Baseline and Restricted profiles | Workload policy |
| [Machine Learning Lens](https://docs.aws.amazon.com/wellarchitected/latest/machine-learning-lens/machine-learning-lens.html) | 19 November 2025 | AI/ML infrastructure |
| [AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework), NIST | Page availability only | AI/ML risk |
| [Disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) | Backup and restore, pilot light, warm standby, multi-site | Recovery strategy |
