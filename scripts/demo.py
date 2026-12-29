"""Build two fictional runs in a new, private directory."""

import argparse
import json
import os
from pathlib import Path

from the_eye import load, severity


def write(root, name, data):
    dest = root / name
    dest.parent.mkdir(exist_ok=True, parents=True)
    dest.write_text(json.dumps(data, sort_keys=True))


def build(root):
    root.mkdir(mode=0o700, parents=True, exist_ok=False)
    policy = {"retired": ["example.invalid/archive"], "added": []}
    write(root, "policy.json", policy)
    receipts = {}
    for step, name in enumerate(["before", "after"]):
        folder = root / name
        pod = {"metadata": {"namespace": "demo", "name": "gateway"}}
        inventory = {"manifests": [pod], "images": []}
        summary = {
            "finished": 1700000000 + step * 86400,
            "failed": 0,
            "errors": [],
            "tag_fallback": 0,
            "complete": True,
            "config_ok": True,
            "images": [],
        }
        all_rows = []
        for i, component in enumerate(["gateway"] if step else ["gateway", "archive"]):
            ref = f"example.invalid/{component}@sha256:" + str(i + step + 1) * 64
            path = f"images/{i + 1}.json"
            inventory["images"].append(
                {"ref": ref, "platform": "linux/arm64", "workloads": [component]}
            )
            rows = [
                {
                    "PkgName": "mock",
                    "VulnerabilityID": "CVE-2099-0001",
                    "Severity": "MEDIUM" if step else "HIGH",
                }
            ]
            if not step and not i:
                rows.append(dict(rows[0]))
            if step:
                rows.append(
                    {"PkgName": "sample", "VulnerabilityID": "LAB-2", "Severity": "LOW"}
                )
            all_rows.extend(rows)
            report = {
                "Metadata": {"ImageConfig": {"os": "linux", "architecture": "arm64"}},
                "ArtifactName": ref,
                "Results": [{"Type": "example", "Vulnerabilities": rows}],
            }
            write(folder, path, report)
            summary["images"].append(
                {
                    "ref": ref,
                    "status": "scanned",
                    "report": path,
                    "counts": severity(rows),
                }
            )
        checks = (
            []
            if step
            else [
                {
                    "Status": "FAIL",
                    "ID": "DEMO-1",
                    "Severity": "HIGH",
                    "Message": "Sample setting",
                }
            ]
        )
        summary.update(
            scanned=len(inventory["images"]),
            discovered=len(inventory["images"]),
            vulnerabilities=severity(all_rows),
            misconfigurations=severity(checks),
        )
        write(folder, "pod-config/1.json", pod)
        write(
            folder,
            "misconfig.json",
            {"Results": [{"Target": "1.json", "Misconfigurations": checks}]},
        )
        write(folder, "inventory.json", inventory)
        write(folder, "summary.json", summary)
        receipts[name] = load(folder).digest
    write(root, "receipts.json", receipts)


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    build(parser.parse_args().directory)
