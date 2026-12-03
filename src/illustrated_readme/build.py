"""Build a portable illustrated README from the release Markdown and film assets.

Requires beautifulsoup4 and markdown-it-py. Public checkout example:
python3 src/illustrated_readme/build.py --root . --output readme/index.html
"""
import argparse
import base64
from html import escape
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit
import os

from bs4 import BeautifulSoup, Tag
from markdown_it import MarkdownIt


PUBLIC = "https://github.com/petergpt/big-paper-audit"
README_FILM = Path("media/readme/science-reporter-one-take")
MARKDOWN = MarkdownIt("commonmark", {"html": True, "linkify": False}).enable("table")
MIME = {".svg": "image/svg+xml", ".png": "image/png", ".webp": "image/webp",
        ".mp4": "video/mp4", ".vtt": "text/vtt", ".ttf": "font/ttf", ".gif": "image/gif"}


def data_uri(path):
    return f"data:{MIME[path.suffix.lower()]};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def fragment(source):
    return BeautifulSoup(MARKDOWN.render(source), "html.parser")


def slug(value):
    return re.sub(r"[^\w\s-]", "", value.casefold()).replace(" ", "-")


def section_groups(nodes, level):
    groups = {}
    current = ""
    groups[current] = []
    for node in nodes:
        if node.name == level:
            current = node.get_text(" ", strip=True)
            groups[current] = []
        else:
            groups[current].append(node)
    return groups


def html(nodes):
    return "".join(str(t) for t in nodes)


def public_url(path):
    """Public destinations for downloaded single-file editions."""
    name = path.name
    if path.parts[0] == "deliverables":
        if name.endswith(".mp4"):
            return f"{PUBLIC}/raw/refs/heads/main/{README_FILM.with_suffix('.mp4')}"
        if name.endswith(".vtt"):
            return f"{PUBLIC}/raw/refs/heads/main/{README_FILM.with_suffix('.vtt')}"
        if name.endswith(".md"):
            return f"{PUBLIC}/blob/main/{README_FILM.with_suffix('.md')}"
        if name.endswith(".pdf"):
            return f"{PUBLIC}/raw/refs/heads/main/paper/big-paper-audit.pdf"
        if "kit" in name:
            return ""  # This workspace-only download is kept beside the standalone page.
        edition = re.fullmatch(r"big-paper-audit-(guide|paper)-v\d+\.html", name)
        if edition:
            return f"{PUBLIC}/raw/refs/heads/main/{edition[1]}/index.html"
        if re.fullmatch(r"big-paper-audit-v\d+\.html", name):
            return f"{PUBLIC}/raw/refs/heads/main/{README_FILM.with_suffix('.html')}"
        return f"{PUBLIC}/blob/main/docs/offline.md"
    if path.as_posix() == "docs/audit-rounds.md":
        return ""
    kind="raw/refs/heads" if path.suffix in (".pdf",".mp4",".vtt") else "blob"
    return f"{PUBLIC}/{kind}/main/{path.as_posix()}"


def rewrite_resources(doc, root, output):
    for img in doc.select("img[src]"):
        ref = urlsplit(img["src"])
        if ref.scheme:
            raise ValueError(f"Expected local README artwork: {img['src']}")
        img["src"] = data_uri(root / unquote(ref.path))
    for source in doc.select("source[srcset]"):
        source["srcset"] = data_uri(root / unquote(source["srcset"]))
    for link in doc.select("a[href]"):
        href = link["href"]
        bits = urlsplit(href)
        if bits.scheme or not bits.path:
            continue
        ref = Path(unquote(bits.path))
        relative = os.path.relpath(root / ref, output.parent)
        suffix = ("#" + bits.fragment) if bits.fragment else ""
        link["href"] = (public_url(ref) or relative) + suffix


def case_section(nodes):
    table = next((t for t in nodes if t.name=="table"), None)
    if table is None:
        return html(nodes)
    body = []
    for tr in table.select("tbody tr"):
        cols = tr.find_all("td", recursive=False)
        if len(cols)!=4:
            raise ValueError("Expected the four-column film case table")
        body.append(f'<article class="case"><div><p class="eyebrow">{cols[1].decode_contents()} · {cols[2].decode_contents()} citations</p><h3>{cols[0].decode_contents()}</h3></div><p>{cols[3].decode_contents()}</p></article>')
    return html(n for n in nodes if n is not table and n.name != "p") + "".join(body) + html(n for n in nodes if n.name=="p")


def charts_section(nodes):
    groups = section_groups(nodes,"h3")
    intro = html(groups.pop(""))
    out = [f'<div class="section-heading"><h2>The audit in charts</h2><div>{intro}</div></div>']
    for title,contents in groups.items():
        pic = next(n for n in contents if n.name=="picture")
        details = [n for n in contents if n.name=="details"]
        copy = [n for n in contents if n is not pic and n.name!="details"]
        out.append(f'<article class="chart" id="{slug(title)}"><div class="chart-copy"><h3>{escape(title)}</h3>{html(copy)}</div><figure>{pic}</figure>{html(details)}</article>')
    return "".join(out)


def build(args):
    root=args.root.resolve()
    output=args.output.resolve()
    readme=args.readme or root/"README.md"
    src=readme.read_text()
    src=re.sub(r"<!--\s*film-preview:start\s*-->.*?<!--\s*film-preview:end\s*-->","",src,flags=re.S)
    doc=fragment(src)
    h1=doc.find("h1").extract()
    # The GitHub edition uses a linked cover image for its title.
    title=h1.get_text(strip=True) or h1.a["title"]
    rewrite_resources(doc,root,output)
    sections=section_groups([t for t in doc.children if isinstance(t,Tag)],"h2")
    opening=sections.pop("")
    chart_nodes=sections["The audit in charts"]
    overview=next((t for t in opening if t.name=="picture"),None)
    if overview is None:
        overview=next(t for t in chart_nodes if t.name=="picture")
        chart_nodes.remove(overview)
    first=next(t for t in opening if t.name=="p")
    hero_links=next(t for t in opening if t.name=="p" and t.find("a"))
    links=[]
    secondary=[]
    watch_url=public_url(README_FILM.with_suffix(".mp4"))
    for a in hero_links.find_all("a"):
        label=a.get_text(" ",strip=True)
        if "branded" in label.lower() or "illustrated readme" in label.lower():
            continue
        if label.lower().startswith("watch"):
            watch_url=a["href"]
            a["href"]="#film"
            a.attrs.pop("data-local",None)
        if "transcript" in label.lower() or "captions" in label.lower() or "player" in label.lower() or "illustrated paper (html)" in label.lower():
            secondary.append(str(a))
        else:
            links.append(str(a))
    opening_note=html(n for n in opening if n is not first and n is not overview and n is not hero_links)
    audit_title="Run your own audit"
    chart_title="The audit in charts"
    case_title="Three findings from the film"
    evidence_title=next(t for t in sections if t.startswith("Explore the "))
    run_id=slug(audit_title)
    case_id=slug(case_title)
    evidence_id=slug(evidence_title)
    chart_id=slug(chart_title)
    font_dir=args.font_dir or root/"src/film/film-assets"
    film=args.film or root/README_FILM.with_suffix(".mp4")
    captions=args.captions or root/README_FILM.with_suffix(".vtt")
    transcript=args.transcript or root/README_FILM.with_suffix(".md")
    poster=args.poster or root/"media/readme/film-poster.png"
    caption_text=captions.read_text()
    if not caption_text.startswith("WEBVTT") or "-->" not in caption_text:
        raise ValueError(f"Unrecognized caption track {captions}")
    trans=fragment(transcript.read_text())
    if trans.h1:
        trans.h1.extract()
    for p in trans.find_all("p"):
        if p.get_text(strip=True).startswith("https://") and p.get_text(strip=True)==PUBLIC:
            a=trans.new_tag("a",href=PUBLIC)
            a.string="Public repository"
            p.replace_with(a)
    film_uri=data_uri(film)
    vtt_uri=data_uri(captions)
    native=f'''<video id="audit-film" controls playsinline preload="metadata" aria-label="Big Paper Audit film" poster="{data_uri(poster)}">
    <source src="{film_uri}" type="video/mp4">
    <track label="English" kind="captions" srclang="en" src="{vtt_uri}">
    <a href="{escape(watch_url, quote=True)}">Watch the film (MP4)</a>
    </video>'''
    player=f'''<section id="film" class="film"><div class="film-inside"><div class="film-heading"><h2>Watch the film</h2><a href="#{case_id}">Read the three cases <span aria-hidden="true">↓</span></a></div>
    {native}
    <div class="film-extra"><details class="transcript"><summary>Read the transcript</summary><div>{trans}</div></details><div class="media-links">{"".join(secondary)}</div></div></div></section>'''
    rest=[]
    for name,contents in sections.items():
        anchor=slug(name)
        if name==chart_title:
            rest.append(f'<section id="{anchor}" class="section charts">{charts_section(contents)}</section>')
        elif name==audit_title:
            rest.append(f'<section id="{anchor}" class="section audit"><h2>{escape(name)}</h2><div>{html(contents)}</div></section>')
        elif name==case_title:
            rest.append(f'<section id="{anchor}" class="section cases"><h2>{escape(name)}</h2>{case_section(contents)}</section>')
        else:
            rest.append(f'<section id="{anchor}" class="section resources"><h2>{escape(name)}</h2><div>{html(contents)}</div></section>')
    font=data_uri(font_dir/"Geist[wght].ttf")
    license_text="\n".join(line.rstrip() for line in (font_dir/"Geist-OFL.txt").read_text().splitlines())
    style=(Path(__file__).parent/"style.css").read_text()
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="Big Paper Audit: the illustrated results, the film, the explorer charts and the guide for running an independent audit."><title>{escape(title)} · Illustrated README</title>
    <style>@font-face{{font-family:Geist;src:url("{font}") format("truetype");font-weight:100 900;font-display:swap}}{style}</style></head><body id="top">
    <a href="#main" class="skip">Skip to results</a>
    <header class="mast wrap"><a class="wordmark" href="#top">{escape(title)}</a><nav aria-label="Page contents"><a href="#film">Film</a><a href="#{chart_id}">Charts</a><a href="#{case_id}">Cases</a><a href="#{run_id}">Run an audit</a></nav></header>
    <main id="main"><div class="wrap"><section class="hero"><div class="hero-title"><h1>Big Paper<br> Audit</h1><div class="intro">{first}</div><div class="hero-links">{"".join(links)}</div></div><figure class="overview">{overview}</figure></section>
    <div class="scope">{opening_note}</div></div>{player}<div class="wrap">{"".join(rest)}</div></main>
    <footer class="wrap"><strong>{escape(title)}</strong><div><a href="{PUBLIC}/blob/main/NOTICES.md">Rights and credits</a><a href="#top">Back to top ↑</a></div></footer>
    <!-- Embedded Geist license\n{license_text.replace("--","—")}\n--></body></html>''',encoding="utf-8")
    print(f"{output} ({output.stat().st_size:,} bytes, {film.name})")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=Path("."))
    parser.add_argument("--output",type=Path,required=True)
    for name in ("readme","film","captions","transcript","poster","font-dir"):
        parser.add_argument("--"+name,type=Path)
    build(parser.parse_args())
