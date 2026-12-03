"""Rebuild the illustrated public paper with python3 paper/build.py."""
from base64 import b64encode
from collections import Counter
from hashlib import sha256
from html import escape
import json
from pathlib import Path
from string import Template
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
from reproduce import check_counts
from analysis_views import ANALYSIS_CSS, render_analysis
from references import render_references
from selected_cases import CASES, CASE_CSS, render_cases


def read_json(name):
    return json.loads((ROOT / "data" / name).read_bytes())


def narration_text(player, transcript):
    """Split the downloadable transcript at the recording credit shared with the public player."""
    with player.open(encoding="utf-8") as lines:
        for line in lines:
            if line.startswith("const filmData = "):
                data, _ = json.JSONDecoder().raw_decode(line.removeprefix("const filmData = "))
                break
        else:
            raise ValueError(f"Missing filmData in {player.name}")

    credit = data["narration"]["credit"].strip()
    text = transcript.decode("utf-8").strip()
    if not credit.startswith("# ") or not text.endswith("\n\n" + credit):
        raise ValueError("The transcript and standalone player disagree on the recording credit")
    script = text.removesuffix(credit).strip()
    if not script.startswith("# "):
        raise ValueError("Missing transcript heading")
    return script.partition("\n")[2].strip(), credit.partition("\n")[2].strip()


def mark(value, maximum, ink):
    """A data-length rectangle with a staggered eight-pixel dot screen."""
    return (f'<svg class="mark" aria-hidden="true" width="100%" height="22" '
            f'data-value="{value}" data-max="{maximum}" focusable="false">'
            f'<rect width="{value / maximum * 100:.10f}%" height="100%" fill="url(#ink-{ink})"/>'
            '</svg>')


def scale(labels):
    return '<div class="scale" aria-hidden="true">' + ''.join(
        f'<span style="left:{i / (len(labels) - 1) * 100}%">{label}</span>'
        for i, label in enumerate(labels)) + '</div>'


def chart_row(label, number, amount, maximum, ink, headline=False):
    summary = f'<div class="row-label"><strong>{number}</strong> {escape(label)}</div>'
    bar = mark(amount, maximum, ink)
    return f'<div class="plot-row">{bar + summary if headline else summary + bar}</div>'


def comparison(rows, maximum):
    return ''.join(chart_row(label, value_label, value, maximum, ink)
                   for label, value_label, value, ink in rows)


def main():
    edition = read_json("edition.json")
    raw = (ROOT / "data/register.json").read_bytes()
    if sha256(raw).hexdigest() != edition["registerSha256"]:
        raise ValueError("The public register differs from the edition record")
    register = json.loads(raw)
    counts = check_counts(register)
    if counts != edition["counts"]:
        raise ValueError("The register totals differ from the edition record")
    usage = read_json("review-usage.json")
    field = {p["id"]: p["field"] for p in register["papers"]}
    sample = Counter(field.values())
    pub = [f for f in register["findings"] if f["scopeType"] == "publication"]
    serious = [f for f in pub if f["grade"] >= 5]

    def by_field(findings):
        return Counter(field[pid] for pid in {f["paperId"] for f in findings})

    any_finding, serious_finding = by_field(pub), by_field(serious)
    field_rows = ''.join(
        f'<tr><th scope="row">{escape(key)}</th><td>{n}</td><td>{any_finding[key]}</td>'
        f'<td>{serious_finding[key]}</td><td class="field-bar">{mark(serious_finding[key], n, "coral")}'
        f'<span>{serious_finding[key] / n:.1%}</span></td></tr>'
        for key, n in sorted(sample.items()))
    sample_n = counts["papers"]
    headlines = [
        ("had at least a minor error in the publication", "papersWithPublicationFindings", "cobalt"),
        ("had a serious publication error", "papersWithMaterialOrCriticalPublicationFindings", "coral"),
        ("had an error that undermined a main conclusion",
         "papersWithCentralClaimWeakenedOrOverturned", "red"),
    ]
    headline_plot = scale(["0", "250", "500", "750", "1,000"]) + ''.join(
        chart_row(label, counts[key], counts[key], sample_n, ink, True) for label, key, ink in headlines)

    checked = [c for c in register["claims"] if c["coverage"] in {"direct", "partial"}]
    outcomes = Counter(c["outcome"] for c in checked)
    outcome_labels = {"consistent": "agreed within the scope tested", "mixed": "gave a mixed result",
                      "discrepancy": "showed a discrepancy", "inconclusive": "were inconclusive"}
    outcome_plot = ''.join(chart_row(label, f"{outcomes[key]:,}", outcomes[key],
                                     len(checked), "red" if key == "discrepancy" else "cobalt")
                           for key, label in outcome_labels.items())
    # Numerical comparisons are transcribed from the named public case notes.
    replay = json.loads((ROOT / "examples/500/replay.json").read_bytes())
    comparisons = {
        "posts": comparison([("Published projection", "≈448m", 448, "coral"),
                             ("Consistent projection", "≈328m", 328, "cobalt")], 500),
        "mammals": comparison([(name, replay[key], float(replay[key]), ink)
                               for key, name, ink in [
                                   ("sheep", "Sheep", "coral"), ("dogs", "Dogs", "coral"),
                                   ("wildLand", "Wild land mammals", "cobalt"),
                                   ("wildMarine", "Wild marine mammals", "cobalt"),
                                   ("allWild", "All wild mammals", "red")]], 65),
        "punishments": comparison([("Punisher contributed more than recipient", "942", 942, "coral"),
                                   ("From above to below the group mean", "733", 733, "cobalt")], 1270),
        "sampler": comparison([("Published table", "15.0%", 15.0, "coral"),
                               ("Expected under the printed method", "4.9874%", 4.9874, "cobalt"),
                               ("Replay over 2,500 repetitions", "5.0193%", 5.0193, "cobalt")], 20),
        "growth": comparison([("Before the new survey", "0%", 0, "coral"),
                              ("With the new survey", "19.98%", 19.98, "cobalt")], 20),
        "ions": comparison([("Entries counted by the code", "32.38bn", 32.38, "coral"),
                            ("Distinct combinations", "5.66bn", 5.66, "cobalt")], 35),
        "moon": comparison([("Table 1", "17.81", 17.81, "coral"),
                            ("Final model outputs", "6.59", 6.59, "cobalt")], 20),
    }
    featured = {18, 22, 37, 54, 67, 154, 164, 500}
    papers = {row["id"]: row for row in register["papers"]}
    for finding in register["findings"]:
        if finding["id"] in featured:
            paper = papers[finding["paperId"]]
            case_note = ROOT / "docs/cases" / f"{finding['id']}.md"
            bibliography = case_note.read_text(encoding="utf-8").split("\n\n")[1]
            title = escape(bibliography.split("*")[1])
            doi = escape(paper["id"], quote=True)
            url = escape(paper["citationUrl"], quote=True)
            date = paper["citationDate"][:10]
            comparisons[f'reference{finding["id"]}'] = (
                f'<cite><a href="https://doi.org/{doi}">{title}</a></cite>'
                f' · <a href="{url}">{paper["citations"]:,} citations</a>'
                f' (OpenAlex, {date})'
            )
    assets = ROOT / "src/film/film-assets"
    font = b64encode((assets / "Geist[wght].ttf").read_bytes()).decode("ascii")
    styles = (HERE / "style.css").read_text().replace("GEIST_FONT", font) + ANALYSIS_CSS
    font_license = (assets / "Geist-OFL.txt").read_text().replace("--", "—")
    prior_html = Template((HERE / "archive-template.html").read_text()).substitute(
        styles="",
        font_license="",
        headline_plot=headline_plot, field_rows=field_rows, analysis=render_analysis(register, mark),
        outcome_plot=outcome_plot, price=f'{float(usage["total"]["estimated_usd"]):,.2f}',
        **comparisons)
    highly_cited = {p["id"] for p in register["papers"] if p["citationBand"] == "10,000+"}
    serious_ids = {f["paperId"] for f in serious}
    cases = render_cases(register)
    case_ids = [case.finding for case in CASES]
    if not case_ids:
        raise ValueError("The paper needs at least one selected case")
    rows = (
        ("papersWithPublicationFindings", "had at least a minor error.", "cobalt"),
        ("papersWithMaterialOrCriticalPublicationFindings", "had serious errors (material or critical).", "coral"),
        ("papersWithCentralClaimWeakenedOrOverturned", "had an error that undermined a main conclusion.", "red"),
    )
    results = "".join(
        f'<div class="result-row"><strong>{counts[key]}</strong><span>{label}</span>'
        f'{mark(counts[key], sample_n, ink)}</div>' for key, label, ink in rows)
    film = ROOT / "media/readme/science-reporter-one-take"
    captions = film.with_suffix(".vtt").read_bytes()
    transcript = film.with_suffix(".md").read_bytes()
    script, credit = narration_text(film.with_suffix(".html"), transcript)
    references = render_references(register, mark, prior_html, case_ids, film_credit=credit,
                                   film_script=script, film_captions=captions.decode("utf-8"))
    page = Template((HERE / "template.html").read_text()).substitute(
        film_mp4=b64encode(film.with_suffix(".mp4").read_bytes()).decode("ascii"),
        film_vtt=b64encode(captions).decode("ascii"), film_md=b64encode(transcript).decode("ascii"),
        styles=styles + (HERE / "edition.css").read_text() + CASE_CSS,
        print_styles=(HERE / "print.css").read_text(),
        font_license=font_license,
        citation_group_size=len(highly_cited), citation_group_serious=len(highly_cited & serious_ids),
        results=results, cases=cases, references=references)
    page = "\n".join(line.rstrip() for line in page.split("\n"))
    (HERE / "index.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    main()
