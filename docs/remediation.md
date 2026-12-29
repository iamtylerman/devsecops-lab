# From detection to a verified change

## Triage

I first determine whether a finding belongs to a running image identity, a configuration check or an artifact that has already left service. I review severity together with exposure, privileges, affected functionality, upstream fixes, exploit evidence and the cost of rollback. A high severity label alone cannot establish reachability.

| Situation | Action | Evidence required to close |
|---|---|---|
| A compatible fixed package exists | Build or select an ARM64 candidate and scan it before rollout. | Reviewed image, observed deployment identity, health checks and a complete follow-up inventory |
| The feature appears unreachable | Record the affected code path and compensating controls. | Documented applicability review and a date to revisit |
| An upgrade risks losing compatibility | Preserve the blocker, owner and reassessment trigger. | Compatible candidate and successful validation |
| The workload is retired | Confirm the workload and identity are absent. | Inventory difference reviewed separately from patch credit |
| A pod check fails | Review the required privilege or configuration and adjust the workload template. | Repeated manifest scan and confirmation that the application still works |

## Change and verify

```mermaid
flowchart LR
  A["Finding"] --> B{"In active scope?"}
  B -->|No| C["Verify retirement"]
  B -->|Yes| D{"Compatible change?"}
  D -->|No| E["Record blocker and revisit"]
  D -->|Yes| F["Scan candidate"]
  F --> G["Controlled rollout"]
  G --> H{"Health and identity verified?"}
  H -->|No| I["Stop and assess rollback"]
  H -->|Yes| J["Complete follow-up scan"]
  C --> J
  J --> K["Reconcile both directions"]
```

The diagram describes the operator process. The public scripts stop at evidence processing and reporting. They do not deploy a candidate, suppress a finding, change acceptance status or authorize an exception.

For a configuration change I compare the failing control, affected workload and replica count. For an image update I preserve the logical workload identity so changing the tag cannot inflate remediation statistics. See the [counting rules](results.md).
