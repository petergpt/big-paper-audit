"""SQLite projection of a schema-validated public register. Positions are zero-based."""

import json
import os
from contextlib import closing
from itertools import zip_longest
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory


# Every projected column also appears in the complete JSON record when present.
_COLUMNS = {
    "papers": "id title field year doi tier citations readingDepth".split(),
    "claims": "paperId id role coverage outcome outcomeGroup statement locator".split(),
    "findings": ("id paperId claimId grade severity scopeType issueType mechanism "
                 "impact novelty role headline").split(),
    "holds": "id paperId claimId rationaleKind detail rationale".split(),
}
_EDGES = {"finding_claim": ("findings", "findingId"), "hold_claim": ("holds", "holdId")}

_KEYS = {
    "papers": "PRIMARY KEY (id)",
    "claims": "PRIMARY KEY (paperId, id), FOREIGN KEY (paperId) REFERENCES papers(id)",
    "findings": """PRIMARY KEY (id), UNIQUE (id, paperId),
                   FOREIGN KEY (paperId) REFERENCES papers(id),
                   FOREIGN KEY (paperId, claimId) REFERENCES claims(paperId, id),
                   FOREIGN KEY (issueType) REFERENCES taxonomy(id)""",
    "holds": """PRIMARY KEY (id), UNIQUE (id, paperId),
                FOREIGN KEY (paperId) REFERENCES papers(id),
                FOREIGN KEY (paperId, claimId) REFERENCES claims(paperId, id)""",
}


def _schema():
    yield "CREATE TABLE metadata (key TEXT NOT NULL PRIMARY KEY, value TEXT NOT NULL)"
    yield """CREATE TABLE taxonomy (id TEXT NOT NULL PRIMARY KEY, label TEXT NOT NULL,
                                    definition TEXT NOT NULL, record TEXT NOT NULL)"""
    for table, columns in _COLUMNS.items():
        declarations = []
        for name in columns:
            integer = name in {"year", "citations", "grade"} or (table, name) == ("findings", "id")
            datatype = "INTEGER" if integer else "TEXT"
            required = " NOT NULL" if name in {"id", "paperId"} else ""
            declarations.append(f"{name} {datatype}{required}")
        yield (f"CREATE TABLE {table} (position INTEGER NOT NULL UNIQUE, "
               f"{', '.join(declarations)}, record TEXT NOT NULL, {_KEYS[table]})")
    for edge, (parent, key) in _EDGES.items():
        datatype = "INTEGER" if parent == "findings" else "TEXT"
        yield f"""CREATE TABLE {edge} (
            {key} {datatype} NOT NULL, paperId TEXT NOT NULL, claimId TEXT NOT NULL,
            position INTEGER NOT NULL, PRIMARY KEY ({key}, position), UNIQUE ({key}, claimId),
            FOREIGN KEY ({key}, paperId) REFERENCES {parent}(id, paperId),
            FOREIGN KEY (paperId, claimId) REFERENCES claims(paperId, id))"""


def _json(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _metadata(data, edition, digest):
    values = {"edition": edition, "registerSha256": digest}
    for key in ("snapshot", "discoveryRoutes"):
        if key in data:
            values[key] = _json(data[key])
    return sorted(values.items())


def _records(table, data):
    for position, record in enumerate(data[table]):
        yield (position, *(record.get(name) for name in _COLUMNS[table]), _json(record))


def _links(parent, data):
    for row in data[parent]:
        primary = row.get("claimId")
        claim_ids = row.get("claimIds", [] if primary is None else [primary])
        for position, claim_id in enumerate(claim_ids):
            yield row["id"], row["paperId"], claim_id, position


def _taxonomy(data):
    for key, item in sorted(data["issueTypes"].items()):
        yield key, item["label"], item["definition"], _json(item)


def write_database(path: Path, data: dict, edition: str, digest: str) -> None:
    """Build a complete catalog at a fresh path, leaving existing files intact."""
    with TemporaryDirectory(dir=path.parent) as stage:
        staged = Path(stage) / "catalog.sqlite"
        with closing(sqlite3.connect(staged)) as db, db:
            db.execute("PRAGMA foreign_keys = ON")
            for ddl in _schema():
                db.execute(ddl)
            db.executemany("INSERT INTO metadata VALUES (?, ?)", _metadata(data, edition, digest))
            db.executemany("INSERT INTO taxonomy VALUES (?, ?, ?, ?)", _taxonomy(data))
            for table, columns in _COLUMNS.items():
                placeholders = ", ".join(["?"] * (len(columns) + 2))
                db.executemany(f"INSERT INTO {table} VALUES ({placeholders})", _records(table, data))
            for edge, (parent, _) in _EDGES.items():
                db.executemany(f"INSERT INTO {edge} VALUES (?, ?, ?, ?)", _links(parent, data))
        os.link(staged, path)


def _compare(table, actual, expected):
    missing = object()
    for index, (got, wanted) in enumerate(zip_longest(actual, expected, fillvalue=missing)):
        if got != wanted:
            raise ValueError(f"{table}: mismatch at comparison row {index + 1}")


def verify_database(path: Path, data: dict, edition: str, digest: str) -> None:
    """Read a consistent snapshot and check its schema, contents, order and references."""
    uri = path.absolute().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        db.execute("BEGIN")
        # Require the actual FK declarations as well as checking their contents.
        stored_schema = db.execute(
            "SELECT sql FROM sqlite_schema WHERE name NOT GLOB 'sqlite_*' ORDER BY sql"
        )
        _compare("schema", stored_schema, ((ddl,) for ddl in sorted(_schema())))
        _compare("integrity_check", db.execute("PRAGMA integrity_check"), [("ok",)])
        _compare("foreign_key_check", db.execute("PRAGMA foreign_key_check"), [])
        _compare("metadata", db.execute("SELECT * FROM metadata ORDER BY key"),
                 _metadata(data, edition, digest))
        _compare("taxonomy", db.execute("SELECT * FROM taxonomy ORDER BY id"), _taxonomy(data))
        for table in _COLUMNS:
            rows = db.execute(f"SELECT * FROM {table} ORDER BY position")
            _compare(table, rows, _records(table, data))
        for edge, (parent, key) in _EDGES.items():
            rows = db.execute(f"""SELECT e.* FROM {edge} AS e
                                  JOIN {parent} AS p ON p.id = e.{key}
                                  ORDER BY p.position, e.position""")
            _compare(edge, rows, _links(parent, data))
