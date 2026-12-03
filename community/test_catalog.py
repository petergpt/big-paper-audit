"""Regression tests for the public community catalog CLI. Run python3 -B community/test_catalog.py."""

from contextlib import closing
from copy import deepcopy
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


HERE = Path(__file__).resolve().parent
EXAMPLE = json.loads((HERE / "example-audit.json").read_bytes())
REVIEW = {"reviewer": "@editor", "status": "accepted", "pr": 12, "date": "2026-12-03",
          "rationale": "Recomputed the practice counts and checked the stated limits."}


class CatalogTests(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.audits = self.root / "audits"
        self.audits.mkdir()
        self.packet = self.audits / "practice-audit.json"
        self.database = self.root / "community.sqlite"

    def cli(self, *args, error=None):
        result = subprocess.run([sys.executable, "-B", str(HERE / "catalog.py"), "--audits-dir",
                                 str(self.audits), *map(str, args)], capture_output=True, text=True)
        if error is None:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self.assertIn(error, result.stderr)

    def test_empty_catalog_and_no_clobber(self):
        (self.audits / "README.md").write_text("Catalog")
        self.cli("--export", self.database)
        with closing(sqlite3.connect(self.database)) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM current_claims").fetchone(), (0,))
        self.database.write_bytes(b"existing data")
        self.cli("--export", self.database, error="File exists")
        self.assertEqual(self.database.read_bytes(), b"existing data")

    def test_starter_and_example_validate_as_drafts_only(self):
        for name in ("audit-template.json", "example-audit.json"):
            with self.subTest(name=name):
                self.packet.write_bytes((HERE / name).read_bytes())
                self.cli("--draft")
                self.cli(error="missing review")
                self.cli("--draft", "--export", self.database, error="cannot export in draft mode")
                self.assertFalse(self.database.exists())

    def test_reviewed_export_and_withdrawal(self):
        accepted = {**EXAMPLE, "review": REVIEW}
        raw = json.dumps(accepted, indent=2) + "\n"
        self.packet.write_text(raw, encoding="utf-8")
        withdrawn = {**accepted, "review": {**REVIEW, "status": "withdrawn"}}
        (self.audits / "withdrawn-replay.json").write_text(json.dumps(withdrawn), encoding="utf-8")
        self.cli("--export", self.database)
        with closing(sqlite3.connect(self.database)) as db:
            self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])
            self.assertTrue(db.execute("PRAGMA foreign_key_list(claims)").fetchall())
            self.assertEqual(db.execute("SELECT record_json FROM audits WHERE id='practice-audit'").fetchone(), (raw,))
            self.assertEqual(db.execute("SELECT COUNT(*) FROM claims").fetchone(), (2 * len(EXAMPLE["claims"]),))
            current = db.execute("SELECT audit_id, record_json FROM current_claims").fetchall()
            self.assertEqual({audit for audit, _ in current}, {"practice-audit"})
            self.assertCountEqual([json.loads(record) for _, record in current], EXAMPLE["claims"])

    def test_review_and_claim_validation(self):
        cases = [
            (("review", "date"), "2026-02-31", "review.date"),
            (("review", "pr"), True, "review.pr"),
            (("review", "status"), "pending", "review.status"),
            (("review", "reviewer"), " ", "review.reviewer"),
            (("claims", 0, "sources"), [], "claims[0].sources"),
            (("claims", 0, "coverage"), "blocked", "requires not_tested"),
            (("claims", 0, "outcome"), "not_tested", "requires not_tested"),
            (("claims", 0, "scope"), "other", "claims[0].scope"),
            (("claims", 0, "sources", 0, "secret"), "unexpected", "unexpected secret"),
            (("claims", 0, "sources", 0, "url"), "https://person@example.org/a", "without credentials"),
            (("paper", "url"), "http://127.0.0.1/a", "public HTTP(S)"),
            (("paper", "url"), "http://localhost/a", "public HTTP(S)"),
            (("paper", "url"), "file:///private", "public HTTP(S)"),
        ]
        for keys, value, message in cases:
            with self.subTest(keys=keys, value=value):
                audit = deepcopy({**EXAMPLE, "review": REVIEW})
                parent = audit
                for key in keys[:-1]:
                    parent = parent[key]
                parent[keys[-1]] = value
                self.packet.write_text(json.dumps(audit))
                self.cli("--export", self.database, error=message)
                self.assertFalse(self.database.exists())

    def test_acceptance_requires_an_attempt(self):
        claim = {**EXAMPLE["claims"][0], "coverage": "unattempted", "outcome": "not_tested"}
        audit = {**EXAMPLE, "claims": [claim], "review": REVIEW}
        self.packet.write_text(json.dumps(audit))
        self.cli(error="at least one attempted or blocked check")
        claim["coverage"] = "blocked"
        self.packet.write_text(json.dumps(audit))
        self.cli()

    def test_duplicate_id_and_duplicate_json_key(self):
        audit = deepcopy(EXAMPLE)
        audit["claims"].append(audit["claims"][0])
        self.packet.write_text(json.dumps(audit))
        self.cli("--draft", error="duplicate claim ID")
        self.packet.write_text('{"paper":{"id":"a","id":"b"}}')
        self.cli("--draft", error="duplicate JSON key")

    def test_unexpected_audit_paths(self):
        for name in ("wrong_name.json", "oops.txt", "UPPER.json"):
            with self.subTest(name=name):
                path = self.audits / name
                path.write_text("{}")
                self.cli("--draft", error=str(path))
                path.unlink()
        self.packet.symlink_to(HERE / "example-audit.json")
        self.cli("--draft", error="regular file")


if __name__ == "__main__":
    unittest.main()
