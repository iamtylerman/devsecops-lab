# Prometheus and Grafana

The running lab keeps the metrics transport separate from the detailed reporting store. This example uses the [node exporter textfile collector](https://github.com/prometheus/node_exporter#textfile-collector) as an alternative transport. Its metrics use the `the_eye_` prefix. It does not require changing the live service, dashboard UID or historical series.

## Generate a local example

```bash
work=$(mktemp -d)
python3 scripts/demo.py "$work/demo"
mkdir "$work/collector"
bash scripts/publish-metrics.sh "$work/demo/after" "$work/demo/receipts.json" "$work/collector"
cat "$work/collector/the-eye.prom"
```

The writer takes a nonblocking lock, writes a temporary file on the same filesystem, checks the receipt and refuses timestamp regression. Only a successful run replaces the collector file. Run the writer in a trusted directory with a group that allows the collector to read the output. The file mode is 0640. The single-run wrapper assumes one logical image per repository. Use the Python CLI with a reviewed alias policy when multiple versions coexist.

## Interpret the dashboard

Import [the-eye.example.json](../dashboards/the-eye.example.json) into an isolated Grafana instance and select a Prometheus datasource. Prometheus must already scrape the collector. The example assumes one publisher. Scope the queries to a specific target before combining multiple sites.

| Signal | Interpretation |
|---|---|
| images and pods | Accepted inventory coverage. A smaller inventory requires explanation. |
| occurrences | Repeated vulnerable package advisory rows. |
| unique_cves | Distinct CVE IDs only. |
| configuration_failures | Failed check occurrences across the supplied pod records. |
| scan_timestamp_seconds | Completion time of the accepted run in Unix seconds. The demo uses historical synthetic timestamps. |
| receipt_match | The most recently exported receipt matched. A stale file can still show 1. |

Use `time() - the_eye_scan_timestamp_seconds` to measure evidence age and `absent(the_eye_scan_timestamp_seconds)` to detect a missing series. Monitor the export job exit status separately. A new scrape of an old file does not prove that a new scan succeeded.

The history panel follows scrape times. Exporting a single file does not backfill prior observations. No advisory IDs, package names, registry digests or pod names appear in the exported labels. Offline tests parse the metric exposition and check every panel query against it. Grafana rendering of this public example still needs a separate import test.
