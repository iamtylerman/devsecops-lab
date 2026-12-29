# Reconciliation of two complete runs

I reconstructed the baseline and comparison snapshots from saved evidence and matched each digest against the independent TrivyHub index. Both inventories passed coverage checks. Only aggregates are included here.

| Measure | 26 Dec 2026 | 29 Dec 2026 | Absent | Newly observed |
|---|---:|---:|---:|---:|
| Image package advisory occurrences | 3,303 | 1,219 | 2,087 | 3 |
| Distinct CVE identifiers | 639 | 294 | 345 | 0 |
| Failed configuration occurrences | 1,220 | 1,176 | 75 | 31 |
| Scanned image references | 41 | 40 | N/A | N/A |
| Pod records checked | 57 | 54 | N/A | N/A |

### What changed

- **Image occurrences:** 3,303 − 2,087 + 3 = 1,219. The net reduction was 2,084. An absent share of 63.18% describes the baseline, not a patch rate.
- **Retirements:** four retired image identities accounted for 1,157 of the 2,087 absent occurrences. The remaining 930 were absent on retained identities. Confirming an individual fix requires deployment evidence.
- **Distinct CVEs:** 639 − 345 + 0 = 294. Three new image rows can appear without adding a new CVE when an identifier is already present elsewhere or an advisory uses another naming scheme.
- **Configuration:** 1,220 − 75 + 31 = 1,176. A repeated check on several replicas contributes several occurrences. The pod population changed, so this is not a compliance score.

### Counting rules

An image occurrence uses a reviewed repository identity, result type, package and advisory ID. Repeated rows keep their multiplicity. A version bump, new digest or severity change alone earns no resolution credit. Unique CVEs are a set of matching identifiers across the entire run. Configuration matching uses namespace, normalized workload, check ID, normalized message and severity. Configuration changes do not count as CVE fixes.

At the reporting check, TrivyHub held 28 historical snapshots. An authenticated read-only Grafana check validated 49 metric values, 33 live queries and 22 snapshot queries with no pending receipts. Those counts describe the private dashboard at that observation time. The public dashboard is a separate, smaller example.

The [portfolio case study](https://github.com/iamtylerman/homelab/blob/main/docs/case-studies/remediation.md) discusses how the retirement finding changed my reporting. This repository focuses on the code that enforces the accounting.
