# Case study · checking a hardened pod twice

The [first manifest](../examples/before.yml) already requires non-root execution, a read-only root filesystem, runtime-default seccomp and no privilege escalation. It also drops Linux capabilities and disables automatic service-account token mounting. Passing those controls left other review questions open.

I used the same local Trivy configuration checks against both synthetic examples. The [second manifest](../examples/after.yml) adds explicit high-numbered user and group IDs and a dedicated namespace.

| Check | First manifest | Second manifest |
|---|---|---|
| KSV-0020 · user ID | Failed | No failure reported |
| KSV-0021 · group ID | Failed | No failure reported |
| KSV-0110 · default namespace | Failed | No failure reported |
| KSV-0125 · trusted registry | Failed | Failed |

The remaining result is intentional. Both examples use the same placeholder registry. Replacing it with a familiar registry just to silence a check would bypass the trust decision. A real release needs an approved source, a verified digest and evidence that the selected UID and GID can access required volumes.

Reproduce the configuration portion after preparing the scanner cache:

```bash
trivy config --misconfig-scanners kubernetes --skip-check-update --disable-telemetry examples
```

The observed four-to-one change belongs to this fixture and check bundle. It is independent of the historical cluster totals. The manifests are for static review and cannot pull the fictional image.

## Linux and configuration compliance

The lab checks ownership and file type before tightening kubelet file permissions. The public [read-only audit](../playbooks/linux-audit.yml) evaluates the service and configuration metadata without printing contents. The [Ansible project](https://github.com/iamtylerman/ansible-kubernetes/blob/main/docs/framework.md) owns the corresponding change workflow.

The original kube-bench job limits its benchmark to the Kubernetes minor release for which it was reviewed. That guard targets 1.35 while the reviewed cluster runs 1.36. I have not claimed a current CIS pass rate. Selecting a compatible profile, reviewing control mappings and collecting a new assessment remain open. A pod misconfiguration scan and a node benchmark answer different questions.
