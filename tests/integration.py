"""Exercise only the synthetic local workflow, never the Linux target inventory."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from prometheus_client.parser import text_string_to_metric_families

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    runs = root / "runs"
    subprocess.run([sys.executable, "scripts/demo.py", runs], check=True)
    subprocess.run(
        [
            "ansible-playbook",
            "-i",
            "localhost,",
            "playbooks/review.yml",
            "-e",
            json.dumps({"evidence_dir": str(runs)}),
        ],
        check=True,
    )
    command = [
        "bash",
        "scripts/publish-metrics.sh",
        runs / "after",
        runs / "receipts.json",
        root,
    ]
    subprocess.run(command, check=True)
    text = (root / "the-eye.prom").read_text()
    metrics = {
        s.name: s.value
        for fam in text_string_to_metric_families(text)
        for s in fam.samples
    }
    if metrics["the_eye_occurrences"] != 2 or metrics["the_eye_receipt_match"] != 1:
        raise RuntimeError("Incorrect metrics")
    dashboard = json.loads(Path("dashboards/the-eye.example.json").read_text())
    for panel in dashboard["panels"]:
        for q in panel["targets"]:
            if q["expr"] not in metrics:
                raise RuntimeError("Unknown metric")
    old_command = command.copy()
    old_command[2] = runs / "before"
    stale = subprocess.run(old_command, capture_output=True, check=False)
    if stale.returncode == 0 or (root / "the-eye.prom").read_text() != text:
        raise RuntimeError("Timestamp regression")
    (runs / "receipts.json").write_text("{}")
    failed = subprocess.run(command, capture_output=True, check=False)
    if failed.returncode == 0 or (root / "the-eye.prom").read_text() != text:
        raise RuntimeError("Collector replaced a verified snapshot")
    print("Passed synthetic receipt, Grafana query coverage and atomic update checks")
