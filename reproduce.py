"""Verify the public register, reproduce the offline index, and optionally export SQLite and JSONL."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True
from src.database import write_database, verify_database
from src.viewer.build import render

ROOT = Path(__file__).resolve().parent
TABLES = ("papers", "claims", "findings", "holds")


def check_counts(data):
    papers = {p["id"] for p in data["papers"]}
    claims = {(r["paperId"], r["id"]) for r in data["claims"]}
    if len(papers) != len(data["papers"]) or len(claims) != len(data["claims"]):
        raise ValueError("Duplicate paper or claim identity")
    for table in TABLES[1:]:
        for row in data[table]:
            if row["paperId"] not in papers:
                raise ValueError("Unknown paper in " + table)
            if any((row["paperId"], c) not in claims for c in row.get("claimIds", [])):
                raise ValueError("Unknown claim in " + table)
    for table in ("findings", "holds"):
        if len({r["id"] for r in data[table]}) != len(data[table]):
            raise ValueError("Duplicate ID in " + table)
    findings = data["findings"]
    pub = [r for r in findings if r["scopeType"] == "publication"]
    counts = {t: len(data[t]) for t in TABLES}
    counts.update(papersWithFindings=len({r["paperId"] for r in findings}),
                  publicationFindings=len(pub), papersWithPublicationFindings=len({r["paperId"] for r in pub}))
    central_claims = {(r["paperId"], r["id"]) for r in data["claims"] if r["role"] == "central"}
    material = [r for r in pub if r["grade"] >= 5]
    central_affected = [r for r in material if r["impact"] in {"weakened", "overturned"}
                        and any((r["paperId"], c) in central_claims for c in r["claimIds"])]
    counts.update(materialOrCriticalPublicationFindings=len(material),
                  papersWithMaterialOrCriticalPublicationFindings=len({r["paperId"] for r in material}),
                  papersWithCentralClaimWeakenedOrOverturned=len({r["paperId"] for r in central_affected}),
                  papersWithCentralClaimOverturned=len({r["paperId"] for r in central_affected
                                                       if r["impact"] == "overturned"}))
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export", type=Path, help="write the index, JSONL tables and SQLite database to a new directory")
    args = parser.parse_args()
    meta = json.loads((ROOT / "data/edition.json").read_bytes())
    blob = (ROOT / "data/register.json").read_bytes()
    digest = hashlib.sha256(blob).hexdigest()
    if digest != meta["registerSha256"]:
        raise ValueError("Register digest differs from the edition record")
    data = json.loads(blob)
    counts = check_counts(data)
    if data["discoveryRoutes"] or counts != meta["counts"]:
        raise ValueError("Register differs from released scope")
    page = render(data, meta["edition"], digest).encode("utf-8")
    if page != (ROOT / "browser/index.html").read_bytes():
        raise ValueError("Rebuilt browser differs from the distributed file")
    if args.export:
        out = args.export.absolute()
        if out.exists():
            parser.error("Choose a new output directory")
        with TemporaryDirectory(dir=out.parent) as scratch:
            stage = Path(scratch) / "export"
            stage.mkdir()
            (stage / "index.html").write_bytes(page)
            for table in TABLES:
                with (stage / (table + ".jsonl")).open("w", encoding="utf-8", newline="\n") as stream:
                    for row in data[table]:
                        stream.write(json.dumps(row, ensure_ascii=False) + "\n")
            db = stage / "catalog.sqlite"
            write_database(db, data, meta["edition"], digest)
            verify_database(db, data, meta["edition"], digest)
            stage.rename(out)
    print(json.dumps(counts, indent=2))


if __name__ == "__main__":
    main()
