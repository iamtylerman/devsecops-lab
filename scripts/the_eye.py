"""Validate immutable scan evidence and emit aggregate data only."""

import argparse
import json
import re
import sys
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

LEVELS = ["CRITICAL", "HIGH", "MEDIUM", "LOW", "UNKNOWN"]


def require(condition):
    if not condition:
        raise ValueError("evidence check failed")


def severity(rows):
    counts = dict.fromkeys(LEVELS, 0)
    for row in rows:
        counts[row.get("Severity", "UNKNOWN")] += 1
    return counts


@dataclass
class Snapshot:
    finished: int
    images: int
    pods: int
    findings: Counter
    config: Counter
    repos: set
    digest: str

    @property
    def cves(self):
        return {
            key[-1]
            for key in self.findings
            if re.fullmatch(r"CVE-\d{4}-\d{4,}", key[-1])
        }

    def metrics(self):
        return {
            "images": self.images,
            "pods": self.pods,
            "occurrences": self.findings.total(),
            "unique_cves": len(self.cves),
            "configuration_failures": self.config.total(),
            "scan_timestamp_seconds": self.finished,
        }


def load(folder, aliases=None, receipts=None):
    """Read in publisher order and bind each input to its relative name."""
    aliases = aliases or {}
    signature = sha256()
    paths = set()
    require(folder.is_dir() and not folder.is_symlink())

    def read(name):
        path = folder / name
        require(
            name not in paths
            and path.is_file()
            and not path.is_symlink()
            and not path.parent.is_symlink()
        )
        paths.add(name)
        raw = path.read_bytes()
        signature.update(name.encode() + b"\0" + sha256(raw).digest())
        return json.loads(raw)

    summary = read("summary.json")
    for field in ("scanned", "discovered", "failed", "tag_fallback"):
        require(type(summary[field]) is int)
    require(summary["complete"] is True and summary["config_ok"] is True)
    require(
        summary["errors"] == [] and summary["failed"] == summary["tag_fallback"] == 0
    )
    require(type(summary["finished"]) is int and summary["finished"] > 0)
    inventory = read("inventory.json")
    expected = {item["ref"]: item for item in inventory["images"]}
    entries = summary["images"]
    require(
        len(expected)
        == len(inventory["images"])
        == len(entries)
        == summary["scanned"]
        == summary["discovered"]
        > 0
    )
    require(set(expected) == {e["ref"] for e in entries})
    findings, config, repos = Counter(), Counter(), set()
    image_rows, checks = [], []
    for entry in entries:
        ref = entry["ref"]
        require(re.fullmatch(r".+@sha256:[0-9a-f]{64}", ref))
        require(
            entry["status"] == "scanned" and expected[ref]["platform"] == "linux/arm64"
        )
        require(
            expected[ref]["workloads"]
            and re.fullmatch(r"images/\d+\.json", entry["report"])
        )
        report = read(entry["report"])
        platform = report["Metadata"]["ImageConfig"]
        require((platform["os"], platform["architecture"]) == ("linux", "arm64"))
        require(
            report["ArtifactName"].removeprefix("docker.io/")
            == ref.removeprefix("docker.io/")
        )
        repo = ref.split("@")[0]
        identity = aliases.get(ref, aliases.get(repo, repo))
        require(isinstance(identity, str) and identity and identity not in repos)
        repos.add(identity)
        rows = []
        require(isinstance(report["Results"], list) and report["Results"])
        for result in report["Results"]:
            for item in result.get("Vulnerabilities", []):
                rows.append(item)
                findings[
                    identity,
                    result.get("Type"),
                    item["PkgName"],
                    item["VulnerabilityID"],
                ] += 1
        require(severity(rows) == entry["counts"])
        image_rows.extend(rows)

    manifests = inventory["manifests"]
    require(isinstance(manifests, list) and manifests)
    seen = set()
    for result in read("misconfig.json")["Results"]:
        name = Path(result["Target"]).name
        require(re.fullmatch(r"\d+\.json", name))
        index = int(name[:-5]) - 1
        require(0 <= index < len(manifests) and index not in seen)
        seen.add(index)
        pod = read("pod-config/" + name)
        require(pod == manifests[index])
        meta = pod["metadata"]
        workload = re.sub(r"-(?:[a-z0-9]{8,10}-)?[a-z0-9]{5}$", "", meta["name"])
        for item in result.get("Misconfigurations", []):
            require(item["Status"] in {"PASS", "FAIL", "EXCEPTION"})
            if item["Status"] == "FAIL":
                checks.append(item)
                msg = item.get("Message", "").replace(meta["name"], workload)
                config[
                    meta["namespace"], workload, item["ID"], msg, item["Severity"]
                ] += 1
    require(len(seen) == len(manifests))
    require(severity(image_rows) == summary["vulnerabilities"])
    require(severity(checks) == summary["misconfigurations"])
    digest = signature.hexdigest()
    if receipts is not None:
        require(receipts[folder.name] == digest)
    return Snapshot(
        summary["finished"], len(entries), len(seen), findings, config, repos, digest
    )


def compare(before, after, retired, added):
    require(before.finished < after.finished)
    require(before.repos - after.repos == set(retired))
    require(after.repos - before.repos == set(added))
    absent = before.findings - after.findings
    removed = sum(n for k, n in absent.items() if k[0] in retired)
    return {
        "baseline": before.metrics(),
        "current": after.metrics(),
        "absent": absent.total(),
        "retired_occurrences": removed,
        "absent_on_retained": absent.total() - removed,
        "new_occurrences": (after.findings - before.findings).total(),
        "absent_cves": len(before.cves - after.cves),
        "new_cves": len(after.cves - before.cves),
        "absent_checks": (before.config - after.config).total(),
        "new_checks": (after.config - before.config).total(),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("current", type=Path)
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--policy", type=Path)
    parser.add_argument("--receipts", type=Path)
    parser.add_argument("--prometheus", action="store_true")
    args = parser.parse_args()
    try:
        policy = json.loads(args.policy.read_text()) if args.policy else {}
        receipts = json.loads(args.receipts.read_text()) if args.receipts else None
        require(not args.receipts or isinstance(receipts, dict))

        def snapshot(path):
            return load(path, policy.get("aliases", {}), receipts)

        current = snapshot(args.current)
        data = current.metrics()
        if args.baseline:
            require(not args.prometheus)
            data = compare(
                snapshot(args.baseline),
                current,
                policy.get("retired", []),
                policy.get("added", []),
            )
        if args.prometheus:
            for key, value in data.items():
                print(f"# TYPE the_eye_{key} gauge\nthe_eye_{key} {value}")
            if args.receipts:
                print("# TYPE the_eye_receipt_match gauge\nthe_eye_receipt_match 1")
        else:
            print(json.dumps(data, indent=2))
    except (ValueError, OSError, KeyError, IndexError, TypeError, AttributeError):
        sys.exit(
            "Evidence rejected. Check coverage, identities, policy and receipts locally."
        )


if __name__ == "__main__":
    main()
