import json
import tempfile
import unittest
from pathlib import Path

from demo import build, write
from the_eye import compare, load


class Evidence(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "demo"
        build(self.root)
        self.path = self.root / "after"
        self.before = load(self.root / "before")
        self.after = load(self.path)

    def change(self, file, mutate):
        data = json.loads((self.path / file).read_text())
        mutate(data)
        write(self.path, file, data)

    def test_counts(self):
        self.assertEqual(self.before.findings.total(), 3)
        self.assertEqual(len(self.before.cves), 1)
        self.assertEqual(len(self.after.cves), 1)
        self.assertEqual(self.after.config.total(), 0)
        self.assertEqual(self.after.findings.total(), 2)

    def test_severity_and_retirement(self):
        delta = compare(self.before, self.after, ["example.invalid/archive"], [])
        for key, value in {
            "absent": 2,
            "retired_occurrences": 1,
            "absent_on_retained": 1,
            "new_occurrences": 1,
            "absent_cves": 0,
            "new_cves": 0,
            "absent_checks": 1,
        }.items():
            self.assertEqual(delta[key], value)

    def test_unreviewed_removal(self):
        with self.assertRaises(ValueError):
            compare(self.before, self.after, [], [])

    def test_invalid_attempt(self):
        for key, value in {
            "complete": False,
            "config_ok": False,
            "errors": ["failure"],
            "failed": 1,
            "tag_fallback": 1,
            "scanned": 0,
        }.items():
            original = (self.path / "summary.json").read_bytes()
            with self.subTest(key=key):
                self.change("summary.json", lambda d, k=key, v=value: d.update({k: v}))
                with self.assertRaises(ValueError):
                    load(self.path)
            (self.path / "summary.json").write_bytes(original)

    def test_wrong_platform(self):
        self.change(
            "images/1.json",
            lambda d: d["Metadata"]["ImageConfig"].update(architecture="other"),
        )
        with self.assertRaises(ValueError):
            load(self.path)

    def test_receipt(self):
        receipts = json.loads((self.root / "receipts.json").read_text())
        load(self.path, receipts=receipts)
        self.change("inventory.json", lambda d: d.update(unexpected=True))
        with self.assertRaises(ValueError):
            load(self.path, receipts=receipts)

    def test_missing_config(self):
        self.change("misconfig.json", lambda d: d.update(Results=[]))
        with self.assertRaises(ValueError):
            load(self.path)

    def test_bad_path(self):
        self.change(
            "summary.json", lambda d: d["images"][0].update(report="../other.json")
        )
        with self.assertRaises(ValueError):
            load(self.path)

    def test_duplicate_identity(self):
        with self.assertRaises(ValueError):
            load(
                self.root / "before",
                {"example.invalid/archive": "example.invalid/gateway"},
            )

    def test_symlink(self):
        path = self.path / "images/1.json"
        moved = path.rename(self.root / "copy")
        path.symlink_to(moved)
        with self.assertRaises(ValueError):
            load(self.path)

    def test_false_clean(self):
        self.change("images/1.json", lambda d: d.update(Results=[]))
        with self.assertRaises(ValueError):
            load(self.path)
