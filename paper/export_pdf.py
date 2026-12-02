"""Print the self-contained paper with headless Chrome. Run python3 paper/export_pdf.py."""
import argparse
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from urllib.parse import quote, unquote, urlsplit, urlunsplit

HERE = Path(__file__).resolve().parent
GITHUB = "https://github.com/petergpt/big-paper-audit"
RAW = "https://raw.githubusercontent.com/petergpt/big-paper-audit/main/"


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = set()

    def handle_starttag(self, tag, attrs):
        if tag == "a" and (href := dict(attrs).get("href")):
            if not href.startswith("data:"):
                self.hrefs.add(href)


def public_url(href, article):
    url = urlsplit(href)
    if url.scheme in ("http", "https") and url.hostname:
        return href
    if url.scheme or url.netloc:
        raise ValueError(f"Unsupported destination {href}")
    if not url.path:
        if url.fragment.startswith("evidence-"):
            record = url.fragment.removeprefix("evidence-")
            note = article.parent.parent / "docs/cases" / f"{record}.md"
            if note.is_file():
                return GITHUB + f"/blob/main/docs/cases/{record}.md"
            return public_url("../browser/index.html#finding-" + record, article)
        return href
    root = article.parent.parent
    target = (article.parent / unquote(url.path)).resolve()
    path = quote(target.relative_to(root).as_posix(), safe="/")
    if target == article and url.fragment:
        return "#" + url.fragment
    if path == "browser/index.html":
        # Serve the public HTML as text/html so finding fragments open the live record.
        return "https://htmlpreview.github.io/?" + RAW + path + ("#" + url.fragment if url.fragment else "")
    elif target.is_dir():
        base = GITHUB + "/tree/main/"
    elif target.suffix in (".pdf", ".mp4", ".vtt", ".json", ".html", ".zip"):
        base = RAW
    else:
        base = GITHUB + "/blob/main/"
    if not target.exists() and target != article.with_name("big-paper-audit.pdf"):
        raise FileNotFoundError(target)
    return urlunsplit((*urlsplit(base + path)[:3], url.query, url.fragment))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", type=Path, default=HERE / "big-paper-audit.pdf")
    args = parser.parse_args()
    article = HERE / "index.html"
    source = article.read_text(encoding="utf-8")
    links = Links()
    links.feed(source)
    destinations = {href: public_url(href, article) for href in sorted(links.hrefs)}
    mapping = json.dumps(destinations).replace("<", r"\u003c")
    prep = """<script>
document.title = 'Big Paper Audit';
const printTargets = new Map(Object.entries(MAPPING));
for (const a of document.querySelectorAll('a[href]')) {
  const href = a.getAttribute('href');
  if (printTargets.has(href)) a.setAttribute('href', printTargets.get(href));
}

</script>""".replace("MAPPING", mapping)
    page = source.replace("</body>", prep + "</body>", 1)
    chrome = os.environ.get("CHROME_BIN") or shutil.which("google-chrome") or shutil.which("chromium")
    if not chrome:
        raise RuntimeError("Set CHROME_BIN to the Chrome or Chromium executable.")
    with tempfile.TemporaryDirectory(prefix="paper-") as tmp, tempfile.TemporaryDirectory(dir="/tmp", prefix="pdf-") as short:
        work = Path(tmp)
        # Chromium needs a short Unix socket path even when scratch is on a deep mount.
        alias = Path(short) / "s"
        alias.symlink_to(work, target_is_directory=True)
        staged = work / "index.html"
        staged.write_text(page, encoding="utf-8")
        pdf = work / "paper.pdf"
        subprocess.run([chrome, "--headless=new", "--disable-background-networking",
                        "--disable-extensions", "--no-first-run", "--no-pdf-header-footer",
                        "--virtual-time-budget=2000",
                        f"--user-data-dir={work / 'profile'}", f"--print-to-pdf={pdf}",
                        staged.as_uri()], env={**os.environ, "TMPDIR": str(alias)}, check=True, timeout=90)
        if not pdf.read_bytes().startswith(b"%PDF-"):
            raise RuntimeError("Chrome did not produce a PDF.")
        with tempfile.NamedTemporaryFile(dir=args.output.parent, delete=False) as partial:
            with pdf.open("rb") as src:
                shutil.copyfileobj(src, partial)
        os.chmod(partial.name, 0o644)
        os.replace(partial.name, args.output)


if __name__ == "__main__":
    main()
