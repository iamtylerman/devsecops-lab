# Evidence contract

The reader consumes a directory per run. Use the [fixture generator](../scripts/demo.py) as the executable example. It emits no operational data. Standalone Trivy files from the candidate scanner do not constitute a full run.

| Relative input | Required relationship |
|---|---|
| summary.json | Successful attempt, complete configuration scan, no error or fallback, positive completion time, matching inventory counts and severity totals |
| inventory.json | One record per image reference and an ordered list of pod manifests |
| images/N.json | A distinct numbered report for each image. The immutable reference must match and the image must be Linux ARM64. |
| misconfig.json | One numbered result per inventoried pod, including pods with no failed checks |
| pod-config/N.json | Exact copy of the corresponding one-based inventory manifest |

## TrivyHub receipt check

Read the summary and inventory first. Visit image reports in summary order, then the configuration report and pod inputs in result order. For each file feed the relative name encoded as UTF-8, one zero byte and the raw SHA-256 digest of the file into the aggregate SHA-256 calculation. Compare its hexadecimal result with the entry keyed by the run directory name.

The reader checks the advertised digest reference and report metadata. It does not retrieve an image or recompute its registry digest from layers. The aggregate receipt detects mismatches with a trusted reference. It cannot establish authenticity if an attacker can replace both the evidence and the receipt index.

Use an independently obtained read-only receipt export with `--receipts`. Without that option the CLI checks coverage and internal consistency only. The collector always requires receipts. The private publisher, application code, credentials and raw snapshots are deliberately excluded.

## Changes to the inventory

The optional policy is a JSON object with an `aliases` map and two lists named `retired` and `added`. Map an exact digest-qualified reference or a repository name to a stable logical identity. Exact references take precedence. Use explicit slots if multiple versions of the same repository coexist. The reader rejects ambiguous duplicates. The lists must match the actual identity differences exactly.

A policy is a review decision. Never generate approval by automatically accepting every removed identity. Check the source deployment, owner and replacement first. The reader refuses missing coverage, duplicate reports, a reversed comparison and unapproved inventory changes. It expects trusted local directories with immutable files, not arbitrary archives uploaded by other users.
