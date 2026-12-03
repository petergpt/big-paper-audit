"""Render an offline index from the caller's validated public register and byte digest."""

import base64
import hashlib
import html
import json
from pathlib import Path
import re
from string import Template


HERE = Path(__file__).resolve().parent


def render(register: dict, edition: str, digest: str) -> str:
    """The caller verifies digest against the original bytes before parsing JSON."""
    if not re.fullmatch("[0-9a-f]{64}", digest):
        raise ValueError("expected a lowercase SHA-256 digest of the public register")
    js = (HERE / "app.js").read_text(encoding="utf-8")
    script_hash = base64.b64encode(hashlib.sha256(js.encode()).digest()).decode()
    data = json.dumps(register, ensure_ascii=True, allow_nan=False, separators=(",", ":"))
    edition_label = re.sub(r"^public-launch-(\d{4}-\d{2}-\d{2})$", r"Public edition · \1", edition)
    chapters = json.loads((HERE.parent / "film" / "case-chapters.json").read_text(encoding="utf-8"))
    film_links = "\n".join(
        f'<a href="#finding-{chapter["findingId"]}">{html.escape(chapter["topic"])}</a>'
        for chapter in chapters
    )
    # HTML tokenization precedes JSON parsing, even in application/json scripts.
    return Template((HERE / "page.html").read_text(encoding="utf-8")).substitute(
        register=data.replace("<", r"\u003c"), edition=html.escape(edition),
        edition_label=html.escape(edition_label), digest=digest, script_hash=script_hash, app=js, film_links=film_links,
        css=(HERE / "style.css").read_text(encoding="utf-8"),
    )
