# Roadmap

v1.0.0 is the planned stable release. Early `v0.y.z` releases [test the pipeline](architecture.md#early-releases) first, starting with `v0.1.0` on 2026-12-27. The [future enhancements](#future-enhancements) below are possible directions, not commitments.

## v1.0.0

v1.0.0 provides the shared AWS and Terraform foundation: state storage, identity, secrets management, approved delivery, monitoring, drift detection and cost controls. The [architecture](architecture.md#implementation-phases) defines its scope and implementation phases.

### What v1.0.0 must allow for

These design choices reduce later redesign and add no extra resources:

- Account, region and environment are inputs.
- State, roles and secrets are separated by project and environment.
- Stacks are small and exchange documented outputs.
- Modules and workflows are versioned and pinned by consumers.

## Future Enhancements

These capabilities are listed in no particular order. None is implemented or scheduled.

- **Advanced AWS networking:** reusable private networks, controlled connectivity and private access to AWS services.
- **Container infrastructure:** shared patterns for building, storing and running container workloads.
- **Kubernetes and Amazon EKS:** managed clusters for workloads that need Kubernetes.
- **AI/ML infrastructure and MLOps:** infrastructure for training, deploying and monitoring models.
- **Multi-account architecture:** stronger separation of environments and central account governance.
- **Advanced security and observability:** broader threat detection, central logging and operational insight.
- **Disaster recovery and scalability:** stronger recovery options and tested capacity growth.

[Chathuranga Sudusinghe](https://github.com/chathuranga-sudusinghe) will decide priorities, scope, dependencies and version numbers during later release planning.

## Versioning

Releases follow [Semantic Versioning](https://semver.org/). The platform's public API is:

- Terraform module inputs, outputs and documented behavior
- Reusable workflow inputs, secrets, outputs and required permissions
- State key layout, role naming and required tags

Compatible fixes are patch releases, compatible additions are minor releases, and incompatible changes are major releases. A version number is assigned only when a release is planned.
