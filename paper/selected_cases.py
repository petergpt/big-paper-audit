"""Editorial copy and diagrams for the selected cases in the illustrated paper."""
from dataclasses import dataclass
from datetime import date
from html import escape
from pathlib import Path


@dataclass(frozen=True)
class Case:
    finding: int
    heading: str
    claim: str
    check: str
    impact: str
    source: str
    graphic: str


CASE_CSS = """
.selected-case{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,.92fr);gap:1.15rem clamp(1.8rem,4.5vw,3.8rem);padding:2.25rem 0;border-top:1px solid var(--rule);break-inside:avoid;align-items:center}
.selected-case .case-field{font-size:.79rem;line-height:1.3;font-weight:740;color:var(--red);margin:0 0 .45rem}
.selected-case h3{font-size:clamp(1.65rem,3vw,2.65rem);line-height:1.04;letter-spacing:-.045em;margin:0 0 1rem}
.selected-case .case-copy p{margin:.52rem 0 0;line-height:1.45;max-width:54ch}
.selected-case .case-copy p:last-child{margin-bottom:0}
.selected-case .case-sources{grid-column:1/-1;font-size:.83rem;line-height:1.5;margin:0}
.selected-case .case-sources a{font-weight:590}
.selected-case figure{margin:0;min-width:0;color:var(--cobalt)}
.selected-case figcaption{margin:0 0 .75rem;padding-bottom:.4rem;border-bottom:1px solid var(--cobalt);font-size:.88rem;line-height:1.3;font-weight:700}
.selected-case .measure{margin-top:.65rem}
.selected-case .measure-label{display:flex;justify-content:space-between;align-items:baseline;gap:.7em;font-size:.88rem;line-height:1.3}
.selected-case .measure-label strong{font-size:1.3rem;letter-spacing:-.04em;white-space:nowrap}
.selected-case .measure svg{display:block;width:100%;height:.75rem;margin-top:.12rem}
.selected-case .diagram{display:block;width:100%;height:auto;overflow:visible}
@media screen and (max-width:680px){
  .selected-case{grid-template-columns:minmax(0,1fr);gap:1.1rem;padding:1.65rem 0}
  .selected-case .case-sources{grid-column:1}
}
@media print{
  .selected-case{padding:5mm 0;gap:3mm 7mm}
  .selected-case h3{font-size:20pt;margin-bottom:3mm}
  .selected-case .case-field{font-size:8.4pt}
  .selected-case .case-copy p{font-size:10.3pt;line-height:1.38;margin-top:1.8mm}
  .selected-case .case-sources,.selected-case figcaption{font-size:8.8pt}
}
"""

def bars(caption, maximum, rows):
    """The bars start at zero and share a scale within each comparison."""
    markup = []
    for label, value, value_label, ink in rows:
        width = value / maximum * 100
        markup.append(
            f'<div class="measure"><div class="measure-label">{escape(label)}'
            f'<strong>{escape(value_label)}</strong></div>'
            f'<svg aria-hidden="true" focusable="false" height="12" width="100%">'
            f'<rect width="100%" height="100%" fill="#253fa2" opacity=".075"/><rect width="{width:.5f}%" height="100%" fill="url(#ink-{ink})"/></svg></div>'
        )
    return f'<figure><figcaption>{escape(caption)}</figcaption>{"".join(markup)}</figure>'


# The ordered cases are fixed editorial choices for this edition; all citation
# counts and their capture dates are read from the edition's public register.
def diagram(caption, description, height, content):
    return (
        f'<figure><figcaption>{escape(caption)}</figcaption>'
        f'<svg class="diagram" viewBox="0 0 340 {height}" role="img" '
        f'aria-label="{escape(description, quote=True)}" fill="currentColor">'
        f'{content}</svg></figure>'
    )


def sampler_diagram():
    # Linear probability axis, 0–20%. Expected and reported means lie on separate rows.
    return diagram(
        "Estimated probability at a known 5% target",
        "The paper reported 15%. The printed rule gives an expected 4.9874%, almost exactly on the target.",
        135, """
        <g font-size="14">
        <path d="M10 47H330 M10 97H330" stroke="#b1adc4" stroke-width="1"/>
        <path d="M90 16V108" stroke="currentColor" stroke-dasharray="3 3"/>
        <text x="90" y="12" text-anchor="middle" font-weight="700">5% target</text>
        <text x="250" y="37" text-anchor="middle" fill="#a83229" font-weight="700">Reported 15%</text>
        <circle cx="250" cy="47" r="7" fill="url(#ink-coral)" stroke="#a83229"/>
        <text x="101" y="86" font-weight="700">Printed rule 4.9874%</text>
        <circle cx="89.7984" cy="97" r="7" fill="url(#ink-cobalt)" stroke="currentColor"/>
        <path d="M10 104v5 M170 104v5 M330 104v5" stroke="currentColor"/>
        <text x="10" y="130">0%</text><text x="170" y="130" text-anchor="middle">10%</text>
        <text x="330" y="130" text-anchor="end">20%</text></g>"""
    )


def contributions_diagram():
    # An explicitly hypothetical group illustrates the difference between the two counting rules.
    columns = [(42, 2, "Recipient"), (124, 4, "Punisher"), (206, 7, "Other"), (288, 7, "Other")]
    shapes = []
    for x, value, label in columns:
        y = 114 - value * 13
        label_y = y - (16 if value == 4 else 5)
        color = "coral" if label in {"Recipient", "Punisher"} else "cobalt"
        shapes.append(f'<rect x="{x - 18}" y="{y}" width="36" height="{114-y}" fill="url(#ink-{color})"/>'
                      f'<text x="{x}" y="{label_y}" font-size="17" font-weight="730">{value}</text>'
                      f'<text x="{x}" y="134" font-size="14">{label}</text>')
    return diagram(
        "An example group · contributions in tokens",
        "The punisher gave 4 tokens and the recipient gave 2. The other two gave 7 each. "
        "The punisher gave more than the recipient. Both gave less than the group mean of 5.",
        140, '<g text-anchor="middle">' + "".join(shapes) + '</g>'
        '<path d="M4 114h330" stroke="currentColor"/>'
        '<path d="M4 49H337" stroke="var(--red)" stroke-width="1.5" stroke-dasharray="4 3"/>'
        '<rect x="2" y="37" width="97" height="20" fill="var(--paper)"/>'
        '<text x="3" y="52" font-size="14" fill="var(--red)" font-weight="700">Group mean 5</text>'
    )


def moon_diagram():
    # The evidence spans four orders of magnitude. Space ticks by log10(ratio).
    from math import log10
    elements = []
    for ratio, label, y, ink in ((7369, "Table 1", 22, "coral"), (27, "Final fit", 78, "cobalt")):
        length = 306 * log10(ratio) / 4
        elements.extend((
            f'<text x="9" y="{y}" font-size="16" font-weight="700">{label}</text>',
            f'<text x="{max(143, 9+length):.2f}" y="{y}" text-anchor="end" font-size="18" '
            f'font-weight="750">≈{ratio:,}:1</text>',
            f'<rect x="9" y="{y+7}" width="{length:.2f}" height="13" fill="url(#ink-{ink})"/>'
        ))
    for i, label in enumerate(("1", "10", "100", "1,000", "10,000")):
        x = 9 + 306 * i / 4
        elements += [f'<path d="M{x} 114v5" stroke="currentColor"/>',
                     f'<text x="{x}" y="137" text-anchor="middle" font-size="13">{label}</text>']
    return diagram("Evidence ratio for the moon model · log scale",
                   "One exponential-trend fit, comparing a planet with a moon against a planet with variable transit times. "
                   "Published ratio about 7,369 to 1. Final ratio about 27 to 1.", 144,
                   "".join(elements) + '<path d="M9 114H315" stroke="currentColor"/>')


CASES = (
    Case(
        56, "Why are some countries richer than others?",
        "The economists attributed at least a quarter of the gap in income per person to how soon countries adopted new technology.",
        "Their graph and spreadsheet still link earlier adoption to higher income. By the authors’ measure, the share is about 15%.",
        "A later study used the larger figure when it attributed 70% of the gap to when and how intensively countries used new technology.",
        "Comin & Hobijn (2010), Fig. 6",
        bars("Share attributed to technology adoption delays", 100, [
            ("Paper’s reading of the graph", 25, "≈25%", "coral"),
            ("Fit saved in the workbook", 15.4535, "15.45%", "cobalt"),
        ]),
    ),
    Case(
        37, "How well can random samples estimate a probability?",
        "Two statisticians tested ways to estimate a probability when the answer was known. The target was 5%. They judged one method, importance sampling, inaccurate because it gave 15%.",
        "With 200 draws, their formula gives an average of 4.99%.",
        "With 160 random draws per method, the one they judged inaccurate comes first in this test.",
        "Gelfand & Smith (1990), Table 2", sampler_diagram(),
    ),
    Case(
        54, "Who punishes low contributors?",
        "Players put money in a shared pot and could pay to punish others. The authors said 74.2% of punishments came from above-average givers targeting someone below average.",
        "Only 733 of 1,270 acts (57.7%) crossed the group average. In 74.2%, the punisher simply gave more than the recipient.",
        "A smaller majority fits the idea that players enforced a group norm.",
        "Fehr & Gächter (2002), p. 137", contributions_diagram(),
    ),
    Case(
        67, "How many possible materials passed the screen?",
        "A team searching for new materials reported that over ten billion combinations of four ions passed its screening rules.",
        "The code counted the same ions in the same proportions more than once. Its 32.38 billion entries represent 5.66 billion distinct candidates.",
        "Which of those candidates form real materials remains open.",
        "Davies et al. (2016), Table 1",
        bars("Four-ion candidates passing both filters", 35, [
            ("Code entries", 32.38, "32.38 billion", "coral"),
            ("Distinct combinations", 5.66, "5.66 billion", "cobalt"),
        ]),
    ),
    Case(
        154, "Does this planet have a moon?",
        "In one analysis of dips in a distant star’s light, the evidence reportedly favored a planet with a moon by about 7,369 to 1 over a lone planet with varying transit times.",
        "That number matches an earlier calculation. The final evidence ratio is about 27 to 1.",
        "The moon still leads, with weaker support. The audit reproduced eight other comparisons.",
        "Teachey & Kipping (2018), Table 1", moon_diagram(),
    ),
)


def render_cases(register):
    papers = {paper["id"]: paper for paper in register["papers"]}
    findings = {finding["id"]: finding for finding in register["findings"]}
    articles = []
    for case in CASES:
        finding = findings[case.finding]
        paper = papers[finding["paperId"]]
        capture = date.fromisoformat(paper["citationDate"][:10])
        citation_date = f"{capture.day} {capture:%b %Y}"
        doi = escape(f'https://doi.org/{paper["doi"]}', quote=True)
        citation_url = escape(paper["citationUrl"], quote=True)
        note = Path(__file__).resolve().parent.parent / "docs/cases" / f"{case.finding}.md"
        base = "https://github.com/petergpt/big-paper-audit/blob/main/"
        print_url = (base + f"docs/cases/{case.finding}.md" if note.exists() else
                     "https://htmlpreview.github.io/?https://raw.githubusercontent.com/"
                     f"petergpt/big-paper-audit/main/browser/index.html#finding-{case.finding}")
        articles.append(f"""
<article class="selected-case" id="case-{case.finding}">
<div class="case-copy">
<div class="case-field">{escape(paper["field"])} · Finding {case.finding}</div>
<h3>{escape(case.heading)}</h3>
<p>{escape(case.claim)}</p>
<p>{escape(case.check)}</p>
<p>{escape(case.impact)}</p>
</div>
{case.graphic}
<p class="case-sources"><a href="{doi}">{escape(case.source)}</a> ·
<a href="{citation_url}">{paper["citations"]:,} citations</a> ({escape(paper["citationSource"])}, {citation_date}) ·
<a class="screen-link" href="#evidence-{case.finding}">Evidence</a><a class="print-link" href="{print_url}">Evidence</a></p>
</article>""")
    return "".join(articles)
