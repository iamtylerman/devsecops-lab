# the-eye architecture

## Running lab

A scheduled or manual job on a separate management workstation locks the workflow before starting. Ansible collects image identities and selected pod specifications. Trivy scans image content for vulnerable packages and pod manifests for configuration failures. Each attempt has its own evidence directory.

```mermaid
flowchart TB
  A["Scheduled or manual run"] --> B["Lock and inventory"]
  B --> I["Trivy image scan"]
  B --> C["Trivy configuration scan"]
  I --> G{"Coverage and identity checks pass?"}
  C --> G
  G -->|No| F["Record failed attempt"]
  F --> L["Keep last complete exposure totals"]
  G -->|Yes| S[("Complete evidence")]
  S --> H["TrivyHub snapshot"]
  H --> R{"ID and digest match?"}
  R -->|No| X["Flag delivery failure"]
  R -->|Yes| V["Verified receipt"]
  S --> M["Aggregate metrics"]
  M --> P[("Prometheus")]
  P --> D["Grafana"]
  S --> T["Prepared detail tables"]
  T --> D
  D -.->|Inspect run| H
  classDef ok fill:#d9f2e9,stroke:#16775e,color:#123d35
  classDef warn fill:#fff0d3,stroke:#a65414,color:#64300e
  class S,V ok
  class F,X warn
```

A reporting outage and a scan failure have different recovery paths. The former can be retried from saved evidence. The latter needs a complete new run. A receipt confirms which bytes arrived, not whether a vulnerability is exploitable.

The lab uses a dedicated metrics service for Prometheus discovery. Its dashboard combines low-cardinality summaries with snapshot-backed detail. This repository demonstrates a smaller textfile-based transport so the reader can test export behavior without a Kubernetes installation.

## Public verification path

```mermaid
sequenceDiagram
  participant O as Operator
  participant V as Evidence reader
  participant S as Saved reports
  participant R as Trusted receipt index
  participant M as Local collector
  O->>V: Select complete run and policy
  V->>S: Reconcile inventory, image and pod records
  S-->>V: Ordered evidence bytes
  V->>R: Compare local digest with recorded value
  alt Matching receipt and acceptable timestamp
    V->>M: Replace aggregate file atomically
    M-->>O: New snapshot available
  else Invalid input or stale snapshot
    V-->>O: Nonzero exit, previous file preserved
  end
```

The example receipt index is fabricated locally. In the lab I obtain the comparison value independently from the reporting service through an authenticated read. The service API is specific to the internal build. No live credentials or service endpoints are required here.

## Status and limits

- **Implemented in the lab:** scan scheduling, ARM64 image and configuration checks, independent snapshots, comparison accounting, metrics and dashboard verification.
- **Tested locally in this repository:** evidence reconstruction, synthetic failure cases, candidate scanning, the Prometheus text format and dashboard query coverage.
- **Planned:** finish the underlying the-eye service rename, qualify an updated benchmark profile and rehearse dashboard recovery from an independent backup. These are not deployment claims.
