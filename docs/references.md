# Reference register

Sources used for project decisions. Unless noted, each entry was checked on 2026-12-22 against the publisher's page. Living documentation has no fixed edition, so recheck it before relying on it for a new decision. Add a new entry when an edition changes and keep the earlier one.

These sources guide the design. No certification or compliance is claimed.

## Governance

Exact pins are kept in the [adoption record](adoption.md#framework-baseline).

| Source | Section used | Purpose |
| --- | --- | --- |
| Central repository governance v1.2.0 | `GOVERNANCE.md`, `docs/repository-security.md`, `docs/repository-setup-checklist.md`, `docs/intellectual-property.md` | Review, protection, publication and licensing |
| AI Agent Governance Framework v3.2.0 | `docs/governance-core.md`, `docs/project-adoption.md`, `docs/ai-tool-governance.md` | Agent authority, safeguards and adoption |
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
| [SLSA](https://slsa.dev/spec/v1.2/), OpenSSF | 1.2 | Future build provenance | No level is claimed |

## AWS

| Source | Edition or section | Use |
| --- | --- | --- |
| [Well-Architected Framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html) | Last updated 16 November 2026 | Architecture review |
| [IAM security best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html) | Temporary credentials for people and workloads | Identity design |
| [IAM OIDC providers](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_providers_create_oidc.html) | Audience claim | GitHub federation |
| [Secrets Manager best practices](https://docs.aws.amazon.com/secretsmanager/latest/userguide/best-practices.html) | Access limits, rotation, monitoring | Secrets design |
| [CloudTrail security best practices](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/best-practices-security.html) | Log file validation, dedicated log bucket | Audit design |
| [AWS Budgets](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html) | Page availability only | Cost alerts, to be reviewed in its phase |
| [Free Tier plans](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html) | Plan expiry and automatic upgrade | Free Plan accounts close when the plan expires. Joining AWS Organizations upgrades the account to a paid plan. |
| [S3 bucket namespaces](https://docs.aws.amazon.com/AmazonS3/latest/userguide/gpbucketnamespaces.html) | Account regional namespace | State bucket naming. AWS provider 6.75.0 documents `bucket_namespace` for [S3 buckets](https://github.com/hashicorp/terraform-provider-aws/blob/v6.75.0/website/docs/r/s3_bucket.html.markdown). |

## Terraform

| Source | Section | Use |
| --- | --- | --- |
| [S3 backend](https://developer.hashicorp.com/terraform/language/backend/s3) | State locking, permissions | S3 lock files. DynamoDB locking is deprecated. |
| [Module sources](https://developer.hashicorp.com/terraform/language/modules/configuration) | Git `ref` with a commit SHA | Pinned module reuse |
| [Style guide](https://developer.hashicorp.com/terraform/language/style) | Formatting | Code conventions |
| [Tests](https://developer.hashicorp.com/terraform/language/tests) | Test files | Offline module tests |
| [Plan command](https://developer.hashicorp.com/terraform/cli/commands/plan) | `-refresh-only`, `-detailed-exitcode`, saved plans | Drift checks. Saved plans can contain sensitive data. |
| [Sensitive data](https://developer.hashicorp.com/terraform/language/manage-sensitive-data) | Ephemeral values, write-only arguments | Keeping secrets out of state. The [secret version resource](https://github.com/hashicorp/terraform-provider-aws/blob/v6.75.0/website/docs/r/secretsmanager_secret_version.html.markdown) documents write-only values for Terraform 1.11 and later. |
| [Providers within modules](https://developer.hashicorp.com/terraform/language/modules/develop/providers) | Provider configuration passed by the caller | Reuse across accounts and regions |

## GitHub

| Source | Section | Use |
| --- | --- | --- |
| [Deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) | Required reviewers, deployment tags | Approval gate. Available only for public repositories on the Free, Pro and Team plans. |
| [OpenID Connect](https://docs.github.com/en/actions/reference/security/oidc) | Immutable subject claims | Repositories created after 15 July 2026 include owner and repository IDs in the subject |
| [OIDC in AWS](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws) | Trust policy conditions | Role trust |
| [OIDC with reusable workflows](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-with-reusable-workflows) | Token claims | Trust for shared workflows |
| [Reviewing deployments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/review-deployments) | Bypassing protection rules | Disabling administrator bypass |
| [Workflow concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency) | Concurrency groups | One deployment at a time |
| [Secure use](https://docs.github.com/en/actions/reference/security/secure-use) | Untrusted pull requests, privileged triggers | Workflow hardening |
| [Reusable workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows) | Location and inputs | Shared delivery workflows |
| [Workflow events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) | `release`, `GITHUB_TOKEN` limits | Release-triggered deployment |
| [Immutable releases](https://docs.github.com/en/code-security/concepts/supply-chain-security/immutable-releases) | Tag and asset protection, attestation | Release integrity |

## Tool versions

Observed as the latest stable releases on 2026-12-22. They are candidates for the CI phase, not adopted versions.

| Tool | Latest release | In the repository now |
| --- | --- | --- |
| [Terraform](https://github.com/hashicorp/terraform/releases/tag/v1.17.3) | 1.17.3 | `>= 1.10, < 2.0` |
| [AWS provider](https://github.com/hashicorp/terraform-provider-aws/releases/tag/v6.75.0) | 6.75.0 | `~> 6.0`, locked at 6.64.0 |
| [configure-aws-credentials](https://github.com/aws-actions/configure-aws-credentials/releases/tag/v6.3.3) | 6.3.3 | Not used |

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
