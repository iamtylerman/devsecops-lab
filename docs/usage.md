# Operator guide

## Requirements

Run from the repository root on Linux. The verifier and demo use only Python 3.12 standard-library modules. Bash, GNU coreutils, awk and flock support the collector. The candidate scanner requires jq, Trivy and a locally prepared vulnerability database and configuration checks. The example was exercised with Trivy 0.77.0. Offline scans depend on the freshness of those local inputs.

The optional checks below use a dedicated environment. Tool versions identify the validation environment, not a claim that every future release is compatible.

```bash
python3.12 -m venv "$HOME/.venvs/devsecops-lab"
source "$HOME/.venvs/devsecops-lab/bin/activate"
python -m pip install ansible-core==2.21.7 ansible-lint==26.11.1 \
  bandit==1.9.4 ruff==0.17.8 prometheus-client==0.27.0 shellcheck-py==0.12.0.1
bash tests/check.sh
```

The suite checks the Python reader, Ansible syntax, strict lint, static analysis and the synthetic metric export. It executes the localhost review play only. No Linux targets or cluster credentials are needed.

## Compare saved runs

```bash
umask 077
work=$(mktemp -d)
python3 scripts/demo.py "$work/demo"
python3 scripts/the_eye.py "$work/demo/after" --baseline "$work/demo/before" \
  --policy "$work/demo/policy.json" --receipts "$work/demo/receipts.json"
ansible-playbook -i localhost, playbooks/review.yml -e "evidence_dir=$work/demo"
```

The demo builds a fictional receipt index for testing. Keep the generated directory outside Git. For real evidence follow the [input contract](evidence.md) and use the Python CLI with original run directory names. The Ansible example expects the specific demo layout. An invalid input returns a nonzero exit status. No results are uploaded.

## Scan an ARM64 candidate and Kubernetes files

Prepare a trusted Linux ARM64 container image archive and populate the Trivy cache separately. Provide an existing image archive through the environment variable below. The directory for output must be new.

```bash
umask 077
work=$(mktemp -d)
bash scripts/scan.sh "${IMAGE_ARCHIVE:?provide a local archive}" examples "$work/candidate"
```

The shell wrapper invokes Trivy for image vulnerabilities and Kubernetes configuration checks. It rejects missing results and a mismatched platform. Its three aggregate values are for candidate review. A successful command does not mean zero vulnerabilities or approval to deploy. Keep the generated JSON and logs private. Review the actual reports before making a change. The examples include a before and after manifest, so a combined aggregate covers both.

## Audit Linux controls

[linux-audit.yml](../playbooks/linux-audit.yml) requires an external authorized inventory with an `audit_targets` group, systemd, kubelet and permission to inspect its configuration file metadata. Review the path and expected policy before using it on a new distribution. It checks service state, ownership, file type and permissions. It does not change permissions or restart the service.

```bash
ansible-playbook -i "${AUDIT_INVENTORY:?provide an external inventory}" \
  playbooks/linux-audit.yml --list-hosts
```

Review the resulting targets before running without `--list-hosts`. An empty group is not proof of compliance. The control is a local policy example, not a complete benchmark.

## Dependencies and attribution

[Trivy](https://github.com/aquasecurity/trivy), [kube-bench](https://github.com/aquasecurity/kube-bench), [Ansible](https://docs.ansible.com/), [Prometheus](https://prometheus.io/), [Grafana](https://grafana.com/oss/grafana/) and [Gitleaks](https://github.com/gitleaks/gitleaks) are external projects. This repository includes no third-party service, scanner database or container image. See [NOTICE](../NOTICE) for TrivyHub attribution.
