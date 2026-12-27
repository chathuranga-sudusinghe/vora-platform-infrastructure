# Terraform

Terraform code for shared platform infrastructure. The [architecture](../../docs/architecture.md) defines boundaries, state layout and delivery.

| Path | Purpose | Status |
| --- | --- | --- |
| [`bootstrap/`](bootstrap/README.md) | State and plan storage, GitHub OIDC, pipeline roles and secrets access | [Deployed](../../docs/evidence/issue-13.md#aws-bootstrap-evidence), 2026-12-27 |
| [`audit/`](audit/) | CloudTrail trail, protected log bucket, alert rules and the alert topic | [Deployed](../../docs/evidence/issue-13.md#first-release-evidence) with `v0.1.0`, 2026-12-27 |
| [`platform/`](platform/) | Release record, then approved shared services | [Deployed](../../docs/evidence/issue-13.md#first-release-evidence) with `v0.1.0`, 2026-12-27 |
| [`pipeline.py`](pipeline.py) | Commands of the [release](../../.github/workflows/release.yml) and [drift](../../.github/workflows/drift.yml) workflows | Used since `v0.1.0`. Only GitHub Actions runs it against AWS. The offline tests call it with stand-ins. |

## Rules

- Pass account, region and environment as inputs. Do not add fixed account values.
- Never commit state, plans, `*.tfvars` or `*.tfbackend` files.
- Only the repository owner runs `bootstrap`. Other stacks deploy through the approved pipeline.
- Projects keep their workloads and roles in their own repositories.
- Start new Terraform source files with the copyright and `SPDX-License-Identifier: Apache-2.0` lines used in `bootstrap/`.

## Remote state

Every stack uses the bucket created by `bootstrap` and its own key:

```text
<project>/<environment>/<stack>/terraform.tfstate
```

To configure a stack once the bucket exists:

1. Add the partial backend block from [`backend.tf.example`](bootstrap/backend.tf.example).
2. Copy [`backend.tfbackend.example`](bootstrap/backend.tfbackend.example) to `backend.tfbackend` in the stack and replace the placeholders. Git ignores the copy.
3. Keep `encrypt`, `use_lockfile` and `allowed_account_ids` set. The last one makes Terraform refuse backend credentials for another account. It does not check who owns the bucket, so confirm the bucket name and [owner](bootstrap/README.md#3-wait-and-check-the-bucket) as well.

These steps are for project stacks. The pipeline passes the same settings to `audit` and `platform` itself, so nobody configures those two by hand. The bootstrap stack keeps its local-first `backend.tf` in the repository and follows its own [backend lifecycle](bootstrap/README.md#backend-lifecycle). In every stack, changing the key later needs a reviewed state migration.

Use the default workspace. Named workspaces store state under a different path and bypass this layout.

## Checks

From the repository root:

```bash
terraform fmt -check -recursive infra/terraform
```

Validation and mock tests run in a [clean clone](../../README.md#local-setup) without AWS credentials. The runbook tests need Bash and Python 3, and no other packages:

```bash
python3 -I infra/terraform/bootstrap/tests/runbook/test_runbook.py
```

The [CI checks](#test-rules) and the [pipeline](../../tests/ci/test_pipeline.py) have their own regression tests, which one command runs. They need Git, Python 3 (checked with 3.12) and Terraform, use synthetic files only, and download nothing. Set `TERRAFORM` to a path to test another version:

```bash
python3 -I tests/ci/test_ci.py
```

[CI](../../docs/architecture.md#continuous-integration) runs the same commands, and adds workflow, secret and security scans. To repeat those, install the [pinned tools](../../docs/references.md#tool-versions) and run them in a clean clone, so that they do not read ignored state files:

```bash
actionlint
gitleaks dir . --redact --ignore-gitleaks-allow
trivy config --misconfig-scanners terraform --skip-check-update --ignorefile .trivyignore.yaml --exit-code 1 .
```

### Test rules

`terraform test` exits with status 0 even when it finds no tests. CI therefore runs [`terraform_checks.py`](../../tests/ci/terraform_checks.py) with each supported version. The script runs `init`, `validate` and `terraform test -json` in every stack, and passes only if:

- the command succeeds. Its exit status is kept when it fails;
- the results come from the expected Terraform version and contain exactly one test plan and one summary;
- the plan has at least one test, and every test file has at least one `run` block;
- every planned test completed and passed once, with none failed or skipped, and the summary agrees;
- the results have the structure, types and progress values that both supported versions write. Repeated tests, repeated keys, invalid text, `NaN` or infinite numbers, and counts that are not whole numbers are rejected; and
- every `*.tftest.hcl` and `*.tftest.json` file in the repository was run, and the lock files did not change.

No test count is fixed, so adding or removing tests needs no workflow change. A lower count does not fail CI, so check removed tests in review.

Terraform finds test files only beside the code or directly in its `tests/` directory. CI rejects files in other places, such as `tests/unit/`, because Terraform would skip them without a warning.

| Adding | What CI needs |
| --- | --- |
| A stack | A committed `.terraform.lock.hcl` and at least one test. CI finds the directory by itself. |
| A reusable module | The same. The module's lock file fixes the provider versions for its own tests only. Stacks that call the module use their own lock file. |
| A helper module inside `tests/` | Not supported yet. CI treats it as a stack. Change the discovery rule when the first one is needed. |

### Stack files

The script copies only these files of each stack. Terraform does not see anything else, so a stack that needs another file fails.

| Location in the stack | Copied files |
| --- | --- |
| The stack directory | `*.tf`, `*.tf.json`, `.terraform.lock.hcl`, test files, mock data (`*.tfmock.hcl`, `*.tfmock.json`) and `*.tftpl` |
| `templates/` | `*.tftpl` |
| `tests/` | Test files and mock data |
| `tests/fixtures/` | Everything |

The run stops before it reads any stack file if:

- the repository contains state, plans, variable files, backend settings, CLI configuration, `.env` files, private keys or credentials, in any directory. Files that Git ignores are not listed or copied, so they do not stop the run;
- a listed path in a stack is a symbolic link or leads through one; or
- a listed file is missing or is not a regular file. Git still lists a deleted file until the deletion is staged.

The names are checked, not the contents. The CI secret scan checks contents.

### Local validation

Run the same script as CI from the repository root. Use `--terraform` for another version:

```bash
python3 -I tests/ci/terraform_checks.py
python3 -I tests/ci/terraform_checks.py --terraform /path/to/terraform-1.11.0 --expect-version 1.11.0
```

- **Temporary folder:** the copies go to the ignored `tmp/` and are removed afterwards. The script checks that `tmp/` is not a symbolic link and that the `/tmp/` rule in the root `.gitignore` applies to it. Your personal Git exclusions and other rules do not count. It ignores `RUNNER_TEMP`. CI selects the runner's folder with `--github-runner`, which works only in GitHub Actions.
- **New files:** the copies include your uncommitted edits. New Terraform files that Git does not track yet are also included, with a warning, because CI will not have them until they are committed. Files that Git excludes are not included and cause no warning. This covers every `.gitignore` file, `.git/info/exclude` and your global Git ignore file. If a new file is missing from a run, check it with `git check-ignore -v <path>`.
- **Your settings:** Terraform gets its own home folder and [CLI configuration](https://developer.hashicorp.com/terraform/cli/config/config-file), and only the variables for the path, language, proxy and certificates. Your `~/.terraformrc`, provider development overrides, `AWS_*` and `TF_*` variables and tokens have no effect.
- **No AWS access:** `init` runs without a backend, the tests use mock providers, and metadata lookups are turned off. This is not a filesystem or network sandbox: a stack with a real provider or an external program could still read files or use the network.

### Provider cache

`init` downloads the AWS provider, about 800 MB unpacked, for every working folder. A shared cache keeps one copy. The script always uses `~/.terraform.d/plugin-cache` and stops if this folder does not exist. To use the cache for your own Terraform commands too, add this line to `~/.terraformrc`:

```hcl
plugin_cache_dir = "$HOME/.terraform.d/plugin-cache"
```

- Terraform links to the cached provider instead of copying it, and still checks it against the committed lock file. All supported Terraform versions can use the same copy.
- `init` still contacts the Terraform Registry for provider metadata.
- The cache does not support parallel `init` runs. The script checks stacks one at a time and locks the cache folder, so a second run waits for the first. Other Terraform commands do not use this lock. Do not run `terraform init` yourself while the script runs.
- Never set `plugin_cache_may_break_dependency_lock_file`. It accepts providers that the lock file does not confirm.
- Only providers are shared. Each run has its own `.terraform/` folder, and state and backend settings are never shared.
- Terraform never removes old versions from the cache. Delete them yourself after a provider upgrade.

CI uses no cache, so every run there is a new download.

### Supported versions

| Component | Declared | Checked in CI |
| --- | --- | --- |
| Terraform | `>= 1.11, < 2.0` | 1.11.0 and 1.17.3 |
| AWS provider | `~> 6.37` | 6.75.0, from the lock file |

Other Terraform and provider versions within the constraints are allowed but not tested. The versions and checksums in CI are for testing this repository. Other projects [choose their own](../../docs/architecture.md#versions-and-releases).

### Security findings

Fix a finding where possible. An exception needs Owner approval and an entry in [`.trivyignore.yaml`](../../.trivyignore.yaml) with a path, a reason and an expiry date. The CI workflow also lists the exact resources, so the same finding on another resource fails. Do not use inline `trivy:ignore` comments or raise the severity threshold. CI ignores `gitleaks:allow` comments. The [adoption record](../../docs/adoption.md#accepted-scan-findings) lists the accepted findings.
