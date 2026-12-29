# devsecops-lab

**How do you prove a vulnerability disappeared without mistaking a broken scan for a fix?**

I built **the-eye** to answer that question in an ARM64 Kubernetes lab. The workflow compares deployed image inventories, checks pod configuration and keeps a receipt for every accepted snapshot. This repository makes the evidence checks reproducible without access to my cluster.

## Results from a verified comparison

| Observation | Why it matters |
|---|---|
| 40 of 40 discovered image references scanned, 54 pod configurations checked | A missing image could make the trend look better for the wrong reason. |
| 2,087 baseline occurrences absent, including 1,157 on retired image identities | Workload retirement accounted for more than half the reduction. |
| 345 distinct CVE identifiers absent | Repeated findings across packages and images make occurrence totals larger than the number of advisories. |
| Two independently reconstructed snapshots matched their TrivyHub receipts | The comparison used the evidence that was published to the reporting service. |

These observations cover **26–29 December 2026**. See the [reconciliation table](docs/results.md) for denominators, newly observed findings and the separate configuration results.

## Try it locally

Python 3.12 and a POSIX shell are sufficient for the synthetic comparison. Run from the repository root. The demo creates a fresh directory outside the checkout and makes no network requests.

```bash
work=$(mktemp -d)
python3 scripts/demo.py "$work/demo"
python3 scripts/the_eye.py "$work/demo/after" \
  --baseline "$work/demo/before" \
  --policy "$work/demo/policy.json" \
  --receipts "$work/demo/receipts.json"
```

The fictional baseline has three occurrences of one CVE. The next run has two occurrences but only one CVE. Two rows disappeared, one new non-CVE advisory appeared and the same CVE remains. The example also includes a changed severity and one retired image.

## Engineering guide

| Topic | Implementation |
|---|---|
| [Architecture and trust boundaries](docs/architecture.md) | Scan acceptance, reporting paths and failure behavior |
| [Operator guide](docs/usage.md) | Local Trivy scanning, security-focused Ansible checks and test dependencies |
| [Evidence contract](docs/evidence.md) | Duplicate detection, artifact matching, stable identity and receipt verification |
| [Prometheus and Grafana](docs/monitoring.md) | Atomic textfile export and an eight-panel importable dashboard |
| [Remediation decisions](docs/remediation.md) | Prioritization, candidate checks and post-deployment verification |
| [Container and host controls](case-studies/hardening.md) | A reproducible pod comparison, Linux controls and the limits of compliance evidence |
| [AI-assisted engineering](case-studies/validation.md) | How I tested generated automation against independent evidence |

The lab implementation uses a private inventory collector, an internal TrivyHub integration and Grafana provisioning. This public edition provides an offline verifier, synthetic runs, a candidate scanner, local reporting examples and an optional read-only Linux audit. It contains no deployment inventory or authenticated uploader.

For the wider platform, see [homelab](https://github.com/iamtylerman/homelab). Reusable cluster roles and the kubelet remediation workflow live in [ansible-kubernetes](https://github.com/iamtylerman/ansible-kubernetes). See [security guidance](SECURITY.md), [license](LICENSE) and [attribution](NOTICE).
