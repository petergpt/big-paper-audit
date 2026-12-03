"""Check community audit packets and optionally export reviewed records to SQLite."""

import argparse
from contextlib import closing
from datetime import date
import ipaddress
import json
import os
from pathlib import Path
import re
import sqlite3
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit


AUDITS = Path(__file__).resolve().parent / "audits"
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
CLAIM_CHOICES = {
    "role": ("central", "key_support", "supplementary"),
    "coverage": ("direct", "partial", "blocked", "unattempted"),
    "outcome": ("consistent", "discrepancy", "mixed", "inconclusive", "not_tested"),
    "scope": ("publication", "release", "downstream"),
}
CLAIM_TEXT = ("id", "statement", "locator", "check", "result", "limits")
PAPER_TEXT = ("id", "title", "version")
AUDIT_TEXT = ("contributor", "selection", "method", "prior_work")


def unique_keys(pairs):
    record = {}
    for key, value in pairs:
        if key in record:
            raise ValueError(f"duplicate JSON key {key!r}")
        record[key] = value
    return record


def fields(record, required, where):
    if not isinstance(record, dict):
        raise ValueError(f"{where} must be an object")
    missing = set(required) - record.keys()
    unknown = record.keys() - set(required)
    if missing:
        raise ValueError(f"{where}: missing {', '.join(sorted(missing))}")
    if unknown:
        raise ValueError(f"{where}: unexpected {', '.join(sorted(unknown))}")


def text_fields(record, keys, where):
    for key in keys:
        value = record[key]
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{where}.{key} must contain text")
        try:
            value.encode("utf-8")
        except UnicodeEncodeError as exc:
            raise ValueError(f"{where}.{key} contains invalid Unicode") from exc


def public_url(record, where):
    text_fields(record, ("url",), where)
    value = record["url"]
    error = f"{where}.url must be a public HTTP(S) URL without credentials"
    if "\\" in value or any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in value):
        raise ValueError(error)
    try:
        parsed = urlsplit(value)
        port = parsed.port
        host = (parsed.hostname or "").rstrip(".").encode("idna").decode("ascii").lower()
    except (ValueError, UnicodeError) as exc:
        raise ValueError(error) from exc
    if parsed.scheme not in {"http", "https"} or not host or parsed.username is not None or port == 0:
        raise ValueError(error)
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        labels = host.split(".")
        if (len(labels) < 2 or not re.fullmatch(r"[a-z][a-z0-9-]*", labels[-1])
                or labels[-1] in {"localhost", "local", "internal", "invalid", "test", "onion"}
                or not all(re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", s) for s in labels)):
            raise ValueError(error) from None
    else:
        if "%" in host or not address.is_global or address.is_multicast:
            raise ValueError(error)


def validate_claim(claim, where):
    fields(claim, (*CLAIM_TEXT, *CLAIM_CHOICES, "sources"), where)
    text_fields(claim, CLAIM_TEXT, where)
    for key, choices in CLAIM_CHOICES.items():
        if claim[key] not in choices:
            raise ValueError(f"{where}.{key} must be one of {', '.join(choices)}")
    tested = claim["coverage"] in ("direct", "partial")
    if tested == (claim["outcome"] == "not_tested"):
        raise ValueError(f"{where}: blocked/unattempted coverage requires not_tested; direct/partial requires a test outcome")
    sources = claim["sources"]
    if not isinstance(sources, list) or (tested and not sources):
        raise ValueError(f"{where}.sources must be a list with at least one source for a completed check")
    for i, source in enumerate(sources):
        location = f"{where}.sources[{i}]"
        fields(source, ("url", "locator", "version"), location)
        text_fields(source, ("locator", "version"), location)
        public_url(source, location)


def validate(record, draft):
    needs_review = not draft or (isinstance(record, dict) and "review" in record)
    required = [*AUDIT_TEXT, "paper", "claims"]
    if needs_review:
        required.append("review")
    fields(record, required, "audit")
    text_fields(record, AUDIT_TEXT, "audit")
    paper = record["paper"]
    fields(paper, (*PAPER_TEXT, "url"), "paper")
    text_fields(paper, PAPER_TEXT, "paper")
    public_url(paper, "paper")
    if not isinstance(record["claims"], list) or not record["claims"]:
        raise ValueError("claims must be a nonempty list")
    seen = set()
    for i, claim in enumerate(record["claims"]):
        validate_claim(claim, f"claims[{i}]")
        if claim["id"] in seen:
            raise ValueError(f"duplicate claim ID {claim['id']!r}")
        seen.add(claim["id"])
    if needs_review:
        review = record["review"]
        fields(review, ("status", "reviewer", "date", "pr", "rationale"), "review")
        text_fields(review, ("reviewer", "date", "rationale"), "review")
        if review["status"] not in ("accepted", "withdrawn"):
            raise ValueError("review.status must be accepted or withdrawn")
        if review["status"] == "accepted" and all(c["coverage"] == "unattempted" for c in record["claims"]):
            raise ValueError("an accepted audit must document at least one attempted or blocked check")
        try:
            day = date.fromisoformat(review["date"])
            if day.isoformat() != review["date"]:
                raise ValueError
        except ValueError:
            raise ValueError("review.date must be a calendar date in YYYY-MM-DD format") from None
        if type(review["pr"]) is not int or not 1 <= review["pr"] <= 2**63 - 1:
            raise ValueError("review.pr must be a positive SQLite integer")


def load_audits(directory, draft):
    records = []
    if not directory.is_dir() or directory.is_symlink():
        raise ValueError(f"{directory}: expected an audit directory")
    for path in sorted(directory.iterdir()):
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"{path}: expected a regular file")
        if path.name == "README.md":
            continue
        if path.suffix != ".json" or not SLUG.fullmatch(path.stem):
            raise ValueError(f"{path}: expected a lowercase, hyphen-separated audit ID ending in .json")
        try:
            raw = path.read_bytes().decode("utf-8")
            record = json.loads(raw, object_pairs_hook=unique_keys)
            validate(record, draft)
        except (ValueError, RecursionError) as exc:
            raise ValueError(f"{path}: {exc}") from exc
        records.append((path.stem, record, raw))
    return records


SCHEMA = """
CREATE TABLE audits (
    id TEXT PRIMARY KEY NOT NULL, paper_id TEXT NOT NULL, title TEXT NOT NULL,
    version TEXT NOT NULL, url TEXT NOT NULL, contributor TEXT NOT NULL,
    selection TEXT NOT NULL, method TEXT NOT NULL, prior_work TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('accepted', 'withdrawn')),
    reviewer TEXT NOT NULL, review_date TEXT NOT NULL, pr INTEGER NOT NULL,
    rationale TEXT NOT NULL, record_json TEXT NOT NULL
);
CREATE TABLE claims (
    audit_id TEXT NOT NULL REFERENCES audits(id), id TEXT NOT NULL,
    statement TEXT NOT NULL, locator TEXT NOT NULL, role TEXT NOT NULL,
    coverage TEXT NOT NULL, outcome TEXT NOT NULL, scope TEXT NOT NULL,
    sources_json TEXT NOT NULL, check_text TEXT NOT NULL, result TEXT NOT NULL,
    limits TEXT NOT NULL, record_json TEXT NOT NULL, PRIMARY KEY (audit_id, id)
);
CREATE VIEW current_claims AS
    SELECT claims.* FROM claims JOIN audits ON audits.id = claims.audit_id
    WHERE audits.status = 'accepted';
"""


def export(records, target):
    """Publish a complete database at a new path, including during concurrent exports."""
    with TemporaryDirectory(dir=target.parent) as directory:
        staged = Path(directory) / "catalog.sqlite"
        with closing(sqlite3.connect(staged)) as db, db:
            db.execute("PRAGMA foreign_keys = ON")
            db.executescript(SCHEMA)
            for audit_id, record, raw in records:
                paper = record["paper"]
                review = record["review"]
                db.execute("INSERT INTO audits VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
                    audit_id, paper["id"], paper["title"], paper["version"], paper["url"],
                    record["contributor"], record["selection"], record["method"], record["prior_work"],
                    review["status"], review["reviewer"], review["date"], review["pr"], review["rationale"], raw))
                for claim in record["claims"]:
                    db.execute("INSERT INTO claims VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)", (
                        audit_id, claim["id"], claim["statement"], claim["locator"], claim["role"],
                        claim["coverage"], claim["outcome"], claim["scope"], json.dumps(claim["sources"]),
                        claim["check"], claim["result"], claim["limits"], json.dumps(claim)))
        os.link(staged, target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audits-dir", type=Path, default=AUDITS, help="directory of audit packets")
    parser.add_argument("--draft", action="store_true", help="also allow packets awaiting review")
    parser.add_argument("--export", type=Path, metavar="NEW.sqlite", help="write a new SQLite catalog")
    args = parser.parse_args()
    if args.draft and args.export:
        parser.error("cannot export in draft mode")
    try:
        records = load_audits(args.audits_dir, args.draft)
        if args.export:
            export(records, args.export)
    except (ValueError, OSError, sqlite3.Error) as exc:
        parser.exit(1, f"error: {exc}\n")
    print(f"Validated {len(records)} audit packet(s).")


if __name__ == "__main__":
    main()
