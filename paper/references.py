"""Offline reference edition for the paper. Build dependencies: markdown-it-py and beautifulsoup4."""
from base64 import b64encode
from gzip import compress
from html import escape
from io import BytesIO
from pathlib import Path
import re
from urllib.parse import urlsplit
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from bs4 import BeautifulSoup
from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parent.parent
REPO = "https://github.com/petergpt/big-paper-audit"
HISTORICAL = {
    22: "Earlier economic growth",
    500: "The mass of wild mammals",
    164: "Fabricated social media posts",
    67: "Distinct four-ion combinations",
    154: "Evidence for an exomoon",
    54: "Altruistic punishment",
    37: "A sampling benchmark",
    18: "A stability-selection guarantee",
}
DOCUMENTS = {
    "docs/methods.md": ("methods-reference", "Methods and scope"),
    "docs/run-an-audit.md": ("audit-guide", "Run your own audit"),
    "docs/independent-reviewer.md": ("independent-reviewer", "Answer-free reviewer brief"),
    "docs/find-papers.md": ("find-papers", "Selecting papers"),
    "docs/compare-auditing-agents.md": ("compare-auditors", "Comparing auditing agents"),
    "docs/practice/library-returns.txt": ("practice", "Practice audit"),
    "docs/practice/review-key.md": ("review-key", "Practice review key"),
    "docs/paper-counts.sql": ("counting-sql", "Counting queries"),
    "docs/data-dictionary.md": ("dictionary", "Register definitions"),
    "docs/review-cost.md": ("cost-reference", "Audit cost"),
    "data/review-usage.json": ("usage-record", "Usage and rates"),
    "data/edition.json": ("edition-record", "Edition and checksums"),
    "docs/offline.md": ("reproduction", "Reproducing the audit"),
    "docs/sources.md": ("sources", "Source guide"),
    "examples/500/case.md": ("replay-500", "Repeat the mammal calculation"),
    "examples/500/greenspoon-check.json": ("calculation-500", "Mammal calculation"),
    "examples/500/replay.json": ("results-500", "Mammal replay output"),
    "examples/500/sources.json": ("inputs-500", "Mammal input versions and credits"),
    "NOTICES.md": ("credits", "Rights and credits"),
    "src/film/film-assets/Geist-OFL.txt": ("geist-license", "Geist license"),
    "src/film/film-assets/Newsreader-OFL.txt": ("newsreader-license", "Newsreader license"),
    "src/film/film-assets/SourceSans3-OFL.txt": ("sourcesans-license", "Source Sans 3 license"),
    "LICENSE": ("mit-license", "MIT license"),
}
ANCHORS = {path: anchor for path, (anchor, _) in DOCUMENTS.items()}
ANCHORS.update({f"docs/cases/{i}.md": f"evidence-{i}" for i in HISTORICAL})
ANCHORS["data/register.json"] = "register-data"


def fold(anchor, label, body):
    return (f'<details id="{anchor}"><summary>{escape(label)}</summary>'
            f'<div class="ref-body">{body}</div></details>')


def slug(text):
    return re.sub(r'[^\w -]', '', text.lower()).replace(' ', '-')


def local_link(source, url):
    """Resolve a documentation link to its copy in the paper, keeping section targets."""
    for prefix in (REPO + "/blob/main/", REPO + "/tree/main/"):
        if url.startswith(prefix):
            source, url = ROOT / "README.md", url.removeprefix(prefix)
            break
    parts = urlsplit(url)
    if parts.scheme or parts.netloc:
        return url
    target = (source.parent / parts.path).resolve() if parts.path else source
    path = target.relative_to(ROOT).as_posix()
    if path == "paper/index.html" and parts.fragment:
        return "#" + parts.fragment
    if path == "browser/index.html" and parts.fragment.startswith("finding-"):
        return "#record-" + parts.fragment[8:]
    if path == "examples/500":
        return "#replay-500"
    if path in ANCHORS:
        return "#" + ANCHORS[path] + ("--" + parts.fragment if parts.fragment else "")
    return REPO + "/blob/main/" + path + ("#" + parts.fragment if parts.fragment else "")


def paper_edition_text(path, raw):
    """Point the repository's viewing instructions and launch credits at this paper's film."""
    if path == "NOTICES.md":
        paragraphs = raw.split("\n\n")
        return "\n\n".join(
            "[Play the Science Reporter film](paper/index.html#science-reporter) · "
            "[Narration credits](paper/index.html#narration-credit)"
            if "(src/film/narration/CREDIT.md)" in paragraph else paragraph
            for paragraph in paragraphs)
    if path == "docs/offline.md":
        return raw.replace(
            "Open the [interactive field guide](../guide/index.html) to watch the film in six chapters.",
            "Watch the [Science Reporter film in this paper](../paper/index.html#science-reporter)."
        ).replace(
            "The media folder contains the film, standalone player, case figures, captions and transcript.",
            "The embedded player includes downloadable English captions and the transcript."
        ).replace(
            " The file includes the complete film, English captions, transcript, typeface and charts."
            " The film plays when you press **Play**.", "")
    return raw


def render_markdown(raw):
    return MarkdownIt("commonmark", {"html": False}).enable("table").render(raw)


def source_document(path, anchor):
    source = ROOT / path
    raw = source.read_text(encoding="utf-8")
    if source.suffix != ".md":
        return '<pre tabindex="0">' + escape(raw) + '</pre>'
    doc = BeautifulSoup(render_markdown(paper_edition_text(path, raw)), "html.parser")
    for title in doc.find_all(re.compile("^h[1-6]$")):
        title["id"] = anchor + "--" + slug(title.get_text())
        title.name = "h4" if title.name == "h1" else "h5"
    for link in doc.find_all("a", href=True):
        if path == "docs/cases/56.md" and link["href"] == "../../src/film/film-assets/figure6-workbook.csv":
            csv_path = source.parent / link["href"]
            link["download"] = csv_path.name
            link["href"] = "data:text/csv;base64," + b64encode(csv_path.read_bytes()).decode("ascii")
        else:
            link["href"] = local_link(source, link["href"])
    for image in doc.find_all("img", src=True):
        filename = (source.parent / image["src"]).resolve()
        if filename.suffix != ".png" or not filename.is_relative_to(ROOT / "media/figures"):
            raise ValueError(f"Unexpected illustration: {filename}")
        if path == "docs/cases/56.md" and filename.name == "finding-56.png":
            # The offline article also gives the plotted line at the precision of the case note.
            graphic = BeautifulSoup(
                '<table><caption>Figure 6 regression slope</caption>'
                '<thead><tr><th scope="col">Source</th><th scope="col">Slope</th></tr></thead>'
                '<tbody><tr><th scope="row">Reported in the paper</th><td>≈0.25</td></tr>'
                '<tr><th scope="row">Saved workbook regression</th><td>0.1545347</td></tr>'
                '<tr><th scope="row">Line on the published axes</th><td>0.15490</td></tr></tbody></table>',
                "html.parser")
            image.parent.insert_after(graphic.table)
        if not filename.is_file() and filename.stem in {"finding-37", "finding-54"}:
            # These cases already have an embedded, accessible vector diagram.
            link = doc.new_tag("a", href="#case-" + filename.stem.split("-")[1])
            link.string = "See the illustrated comparison"
            image.replace_with(image.get("alt", "") + " ", link)
            continue
        image["loading"] = "lazy"
        image["src"] = "data:image/png;base64," + b64encode(filename.read_bytes()).decode()
    for table in doc.find_all("table"):
        container = doc.new_tag("div", attrs={"class": "ref-table", "tabindex":"0", "role":"region",
                                               "aria-label":"Scrollable reference table"})
        table.wrap(container)
    return str(doc)


def download_kit(base, names, filename, label):
    """Embed a deterministic ZIP with the relative paths used in its source documents."""
    buffer = BytesIO()
    with ZipFile(buffer, "w") as archive:
        for name in sorted(names):
            entry = ZipInfo(name, date_time=(2026, 12, 2, 0, 0, 0))
            entry.compress_type = ZIP_DEFLATED
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, (base / name).read_bytes())
    data = b64encode(buffer.getvalue()).decode("ascii")
    return f'<p><a download="{filename}" href="data:application/zip;base64,{data}">{label}</a></p>'


def render_record(finding, paper, claims):
    number = finding["id"]
    parts = [f'<p><cite><a href="{escape(paper["url"], quote=True)}">{escape(paper["title"])}</a></cite>'
             f' ({paper["year"]}). {escape(paper["field"])}. {escape(finding["severity"])} '
             f'({finding["grade"]}/10), {escape(finding["scopeType"])}.</p>']
    if paper.get("citationUrl") and paper.get("citations") is not None:
        parts.append(f'<p><a href="{escape(paper["citationUrl"], quote=True)}">'
                     f'{paper["citations"]:,} citations</a> · {escape(paper["citationSource"])} · '
                     f'{escape(paper["citationDate"][:10])}</p>')
    seen = set()
    for key, label in (("reported", "Reported claim"), ("detail", "Finding"), ("corrected", "Correction"),
                       ("testResult", "Checked result"), ("derivation", "Derivation"),
                       ("consequence", "Consequence"), ("whatHolds", "What still holds"),
                       ("scope", "Scope"), ("gradeReason", "Reason for grade"), ("priorityEvidence", "Earlier disclosure")):
        if finding.get(key) and finding[key] not in seen:
            seen.add(finding[key])
            parts.append(f'<h5>{label}</h5><p>{escape(finding[key])}</p>')
    for claim in claims:
        parts.append(f'<h5>Claim {escape(claim["id"])} · {escape(claim["coverage"])} check</h5>'
                     f'<p>{escape(claim["statement"])}</p>')
        for key, label in (("locator", "Source location"), ("method", "Check"), ("result", "Result"),
                           ("scope", "Scope"), ("nextEvidence", "Open evidence")):
            if claim.get(key):
                parts.append(f'<p><strong>{label}</strong> · {escape(claim[key])}</p>')
    sources = list(finding.get("sources", []))
    for claim in claims:
        sources.extend(claim.get("sources", []))
    unique = dict.fromkeys((s.get("url"), s.get("locator"), s.get("version")) for s in sources)
    if unique:
        parts.append("<h5>Sources and locators</h5><ul>")
        for url, locator, version in unique:
            text = escape(locator or url or "Recorded source")
            text = f'<a href="{escape(url, quote=True)}">{text}</a>' if url else text
            parts.append(f'<li>{text}' + (f' · {escape(version)}' if version else '') + '</li>')
        parts.append("</ul>")
    return fold(f"record-{number}", f"Finding {number} and linked claim records", ''.join(parts))


REF_STYLE = """
#references{border-top:2px solid currentColor;padding-block:2rem 3rem;color:var(--cobalt,#253fa2)}
#references h2{font-size:clamp(1.8rem,4vw,3.4rem);margin:0 0 1rem}
#references details{border-top:1px solid var(--rule,#aab0d2)}
#references summary{padding:.85rem 0;font-size:1.08rem;font-weight:650;cursor:pointer}
#references summary:focus-visible,#references button:focus-visible{outline:3px solid var(--red,#b53a30);outline-offset:2px}
#references .ref-body{padding:0 0 1.1rem clamp(.5rem,2vw,1.5rem);max-width:100%;min-width:0}
#references .ref-body h4{font-size:1.35rem;margin:1rem 0 .6rem}
#references .ref-body h5,#references .figure-title{font-size:1rem;margin:.9rem 0 .3rem}
#references p,#references li{max-width:76ch;margin:.4rem 0;overflow-wrap:anywhere;line-height:1.55}
#references a{overflow-wrap:anywhere}
#references img{display:block;width:min(100%,48rem);height:auto;margin:1rem 0}
#references .section-head{display:block;margin:0 0 1rem}
#references .ref-body .section{margin:0;padding:0;border:0}
#references .ref-body .section h2,#references .ref-body .section h3{font-size:1.15rem;margin:.8rem 0}
#references .ref-body .section h2{display:none}
#references .ref-table{overflow:auto}
#references .ref-table table{min-width:min(36rem,100%);width:100%;table-layout:auto;border-collapse:collapse}
#references .ref-table th,#references .ref-table td{text-align:left;padding:.4rem;vertical-align:top;overflow-wrap:anywhere}
#references pre{max-width:100%;white-space:pre-wrap;overflow-wrap:anywhere;font-size:.85rem}
#references blockquote{margin:.8rem 0;border-left:3px solid currentColor;padding-left:1rem}
#references .ref-index{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,15rem),1fr));gap:.45rem 1.1rem;margin:.4rem 0 1.1rem}
@media print{#references{display:none!important}}
"""

REF_SCRIPT = """
(function(){
  function reveal(id, scroll) {
    const target = document.getElementById(id);
    if (!target) return false;
    for (let item = target; item; item = item.parentElement) {
      if (item.tagName === "DETAILS") item.open = true;
    }
    if (scroll) target.scrollIntoView({block:"start"});
    return true;
  }
  document.addEventListener("click", event => {
    const a = event.target.closest("a");
    if (!a || event.defaultPrevented || event.button || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    const inCheckout = location.pathname.endsWith("/paper/index.html") || location.pathname.endsWith("/paper/");
    if (a.dataset.offlineTarget && !inCheckout) {
      event.preventDefault();
      location.hash = a.dataset.offlineTarget;
      reveal(a.dataset.offlineTarget, true);
    } else if (a.getAttribute("href")?.startsWith("#")) {
      reveal(a.hash.slice(1), false);
    }
  });
  function locate() { if (location.hash) reveal(location.hash.slice(1), true); }
  window.addEventListener("hashchange", locate);
  if (location.hash) requestAnimationFrame(locate);
})();
"""


def render_references(register, mark, prior_html, selected_ids=(), *, film_credit, film_script, film_captions):
    """Build expandable references from checked source files and the previous paper figures."""
    old = BeautifulSoup(prior_html, "html.parser")
    findings = {row["id"]: row for row in register["findings"]}
    papers = {row["id"]: row for row in register["papers"]}
    cases = dict.fromkeys([*HISTORICAL, *map(int, selected_ids)])
    for number in cases:
        row = findings[number]
        paper = papers[row["paperId"]]
        claims = [c for c in register["claims"] if c["paperId"] == paper["id"] and c["id"] in row["claimIds"]]
        body = ""
        case_doc = f"docs/cases/{number}.md"
        if (ROOT / case_doc).is_file():
            ANCHORS[case_doc] = f"evidence-{number}"
            body += source_document(case_doc, f"evidence-{number}")
        if number in HISTORICAL:
            figure = old.select_one(f"#finding-{number} figure, #finding-{number} .numbers")
            if not figure:
                raise ValueError(f"Missing historical comparison for finding {number}")
            body += str(figure)
        body += render_record(row, paper, claims)
        cases[number] = fold(f"evidence-{number}", HISTORICAL.get(number) or row.get("headline") or paper["title"], body)

    case_links = ''.join(f'<a href="#evidence-{i}">{escape(title)}</a>' for i, title in HISTORICAL.items())
    archive = fold("historical-cases", "Eight historical cases",
                   f'<nav class="ref-index" aria-label="Historical cases">{case_links}</nav>'
                   + ''.join(cases[i] for i in HISTORICAL))
    extra = ''.join(case for i, case in cases.items() if i not in HISTORICAL)
    if extra:
        archive += fold("selected-records", "Featured finding records", extra)

    plots = []
    for anchor in ("results", "mapping", "field-discrepancies", "severity", "issue-impact", "prior-disclosure", "fields"):
        section = old.find("section", id=anchor)
        title = section.h2.get_text(strip=True)
        section["id"] = "figure-" + anchor
        plots.append(fold("plot-" + anchor, title, str(section)))
    archive += fold("plots", "Plots and field tables", ''.join(plots))
    reviewer_filename = "independent-reviewer.md"
    reviewer_data = b64encode((ROOT / "docs" / reviewer_filename).read_bytes()).decode("ascii")
    reviewer_download = (
        f'<p><a download="{reviewer_filename}" href="data:text/markdown;charset=utf-8;base64,{reviewer_data}">'
        'Download the answer-free reviewer brief (.md)</a></p>')
    guide_kit = download_kit(
        ROOT / "docs",
        ["run-an-audit.md", reviewer_filename, "find-papers.md", "compare-auditing-agents.md",
         "practice/library-returns.txt", "practice/review-key.md"],
        "big-paper-audit-guide.zip", "Download the guide and practice files (.zip)")
    example = ROOT / "examples/500"
    replay_files = ["case.md", "check.py", "greenspoon-check.json", "replay.json", "sources.json"]
    replay_files += [p.relative_to(example).as_posix() for p in (example / "inputs").glob("*.csv")]
    replay_kit = download_kit(example, replay_files, "big-paper-audit-mammal-replay.zip",
                              "Download the replay and four input tables (.zip)")
    inserts = {"methods-reference": str(old.select_one("#methods .two")),
               "audit-guide": guide_kit, "independent-reviewer": reviewer_download, "replay-500": replay_kit}
    sources = {anchor: fold(anchor, label, inserts.get(anchor, "") + source_document(path, anchor))
               for path, (anchor, label) in DOCUMENTS.items()
               if path != "NOTICES.md"}
    credits = source_document("NOTICES.md", "credits")
    credits += "\n".join((
        fold("narration-credit", "Narration attribution", render_markdown(film_credit).rstrip()),
        fold("film-script", "Narration script", render_markdown(film_script).rstrip()),
        fold("film-cues", "English caption cues", '<pre tabindex="0">' + escape(film_captions) + '</pre>'),
    ))
    for key in ("geist-license", "newsreader-license", "sourcesans-license", "mit-license"):
        credits += sources.pop(key)
    sources["credits"] = fold("credits", "Rights and credits", credits)
    archive += sources.pop("methods-reference") + sources.pop("audit-guide")
    data = compress((ROOT / "data/register.json").read_bytes(), compresslevel=6, mtime=0)
    sources["register-data"] = fold("register-data", "Download public register",
        '<p>All 1,000 papers, 14,541 claims, 3,764 accepted findings and 611 holds. '
        'Decompress the file to recover the original JSON.</p>'
        f'<a download="register.json.gz" href="data:application/gzip;base64,{b64encode(data).decode()}">'
        'Download register.json.gz</a>')
    archive += fold("reference-library", "Data, sources and audit tools", ''.join(sources.values()))
    return ('<style>' + REF_STYLE + '</style><section id="references" aria-labelledby="references-title">'
            '<h2 id="references-title">Evidence and references</h2>' + archive + '</section>'
            '<script>' + REF_SCRIPT + '</script>')
