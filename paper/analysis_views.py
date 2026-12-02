"""Build public paper figures from the released register. All charts are static HTML or SVG."""
from collections import Counter, defaultdict
from html import escape
from math import ceil, log10


ANALYSIS_CSS = """
.analysis-view .section-head { margin-bottom: 1.55rem; }
.analysis-view .table-wrap { margin-top: .65rem; }
.analysis-view .figure-title { margin-bottom: .7rem; }
.analysis-view figure + figure { margin-top: 1.4rem; }
.analysis-view .two > figure { margin-top: 0; }
.analysis-view .count-table td { font-variant-numeric: tabular-nums; }
.analysis-view .count-table th:first-child { width: 38%; }
.analysis-view .count-table th:last-child { width: 24%; }
.analysis-view .count-table .track { padding-left: 1rem; }
.analysis-view .count-table .mark { height: .75rem; }
.analysis-view .field-table th:first-child { width: 31%; }
.analysis-view .field-table th:last-child { width: 21%; }
.analysis-view .scatter { width: 100%; }
.analysis-view .scatter th:first-child { width: 6%; }
.analysis-view .scatter th:nth-child(2) { width: 9%; }
.analysis-view .scatter th:nth-child(4) { width: 8%; }
.analysis-view .scatter th:last-child { width: 10%; }
.analysis-view .scatter td { padding-block: .23rem; }
.analysis-view .scatter th:nth-child(3) { text-align: center; }
.analysis-view .scatter .plot-cell { padding-inline: 1rem; }
.analysis-view .scatter-strip { display: block; height: 1.45rem; overflow: visible; color:var(--cobalt); background-image:linear-gradient(to right,var(--light-rule) 1px,transparent 1px); }
.analysis-view .scatter-axis { position: relative; height: 1.45em; margin: .2rem 1rem 0; font-size: .78rem; font-weight: 500; }
.analysis-view .scatter-axis span { position:absolute; bottom:0; transform:translateX(-50%); }
.analysis-view .scatter-axis span:first-child { transform:none; }
.analysis-view .scatter-axis span:last-child { transform:translateX(-100%); }
.analysis-view .scatter tr[data-band="Material"] .scatter-strip { color: var(--red); }
.analysis-view .scatter tr[data-band="Critical"] .scatter-strip { color: var(--red); }
.analysis-view .scatter tr[data-band="Material"] circle { fill: var(--coral); stroke:var(--red); stroke-width:.45px; }
.analysis-view .source-note { margin: .75rem 0 1rem; max-width: 84ch; }
.analysis-view .count-table, .analysis-view .scatter { margin-bottom: 1rem; }
.analysis-view .dist-label { display:flex; gap:1rem; justify-content:space-between; font-size:.96rem; margin-bottom:.15rem; }
.analysis-view .dist-label strong { white-space:nowrap; font-variant-numeric:tabular-nums; }
.analysis-view .dist-row { margin-block:.8rem; }
.analysis-view .dist-row .mark { height:.85rem; }
@media(max-width:650px) {
  .analysis-view .scatter { font-size:.76rem; }
  .analysis-view .scatter thead th { font-size:.65rem; }
  .analysis-view .scatter th:first-child { width:10%; }
  .analysis-view .scatter th:nth-child(2) { width:14%; }
  .analysis-view .scatter th:nth-child(4) { width:8%; }
  .analysis-view .scatter th:last-child { width:11%; }
  .analysis-view .scatter .plot-cell { padding-inline:.4rem; }
  .analysis-view .scatter-axis { margin-inline:.4rem; font-size:.64rem; }
  .analysis-view .scatter-axis .intermediate { display:none; }
  .analysis-view .count-table th:first-child { width:33%; }
  .analysis-view .count-table th:last-child { width:20%; }
  .analysis-view .field-table th:first-child { width:32%; }
  .analysis-view .field-table th:last-child { width:18%; }
  .analysis-view .count-table .track { padding-left:.4rem; }
}
@media screen and (max-width:520px) {
  .analysis-view .count-table, .analysis-view .count-table tbody { display:block; }
  .analysis-view .count-table thead { position:absolute; overflow:hidden; width:1px; height:1px; clip-path:inset(50%); }
  .analysis-view .count-table tbody tr { display:grid; grid-template-columns:repeat(4,minmax(0,1fr));
    gap:.4rem; padding:.75rem 0; border-top:1px solid var(--rule); }
  .analysis-view .count-table.field-table tbody tr { grid-template-columns:repeat(3,minmax(0,1fr)); }
  .analysis-view .count-table tbody th:first-child, .analysis-view .count-table tbody .track { grid-column:1/-1; width:auto; }
  .analysis-view .count-table tbody td, .analysis-view .count-table tbody th { padding:0; border:0; text-align:left; }
  .analysis-view .count-table tbody td::before { display:block; font-size:.7rem; line-height:1.3; font-weight:600; }
  #mapping td:nth-child(2)::before { content:"Mapped" } #mapping td:nth-child(3)::before { content:"Direct" }
  #mapping td:nth-child(4)::before { content:"Partial" } #mapping td:nth-child(5)::before { content:"Blocked" }
  .field-table td:nth-child(2)::before { content:"Checked" } .field-table td:nth-child(3)::before { content:"Discrepancies" }
  .field-table td:nth-child(4)::before { content:"Share" }
  .analysis-view .scatter th:nth-child(2) { width:17%; }
}
@media print {
  .analysis-view .section-head { margin-bottom:4mm; }
  .analysis-view .section-head p { font-size:10pt; }
  .analysis-view .dist-row { margin-block:2mm; }
  .analysis-view .dist-label { font-size:8.5pt; }
  .analysis-view .scatter td { padding-block:.6mm; }
  .analysis-view .count-table td, .analysis-view .count-table th { padding-block:1.3mm; }
  .analysis-view .scatter-strip { height:3.7mm; }
}
"""

ROLES = {"central": "Main claim", "key_support": "Key supporting claim",
         "supplementary": "Supplementary claim"}
IMPACTS = {"interpretation_corrected": "Interpretation corrected", "reuse_corrected": "Reuse corrected",
           "estimate_changed": "Estimate changed", "weakened": "Claim weakened",
           "overturned": "Claim overturned", "strengthened": "Claim strengthened"}
PRIOR = {"unresolved": "Priority unresolved", "reported_before": "Previously reported",
         "no_prior_found": "No prior report found"}
BANDS = (("Local", "Grades 1–4", "cobalt"), ("Material", "Grades 5–7", "coral"),
         ("Critical", "Grades 8–10", "red"))


def section(anchor, title, summary, body):
    return (f'<section id="{anchor}" class="section analysis-view"><div class="section-head">'
            f'<h2>{title}</h2><p>{summary}</p></div>{body}</section>')


def distributions(caption, values, maximum, mark):
    rows = []
    for label, value, ink in values:
        rows.append(f'<div class="dist-row"><div class="dist-label"><span>{escape(label)}</span>'
                    f'<strong>{value:,}</strong></div>{mark(value, maximum, ink)}</div>')
    return f'<figure><figcaption class="figure-title">{caption}</figcaption>{"".join(rows)}</figure>'


def mapping(claims, mark):
    roles = Counter(c["role"] for c in claims)
    coverage = Counter((c["role"], c["coverage"]) for c in claims)
    rows = []
    for role, label in ROLES.items():
        n = roles[role]
        rows.append(f'<tr><th scope="row">{label}</th><td>{n:,}</td>'
                    f'<td>{coverage[role, "direct"]:,}</td><td>{coverage[role, "partial"]:,}</td>'
                    f'<td>{coverage[role, "blocked"]:,}</td>'
                    f'<td class="track">{mark(n, len(claims), "cobalt")}</td></tr>')
    table = ('<figure><figcaption class="figure-title">Mapped claims by role and check coverage</figcaption>'
             '<div class="table-wrap"><table class="count-table"><thead><tr>'
             '<th scope="col">Claim role</th><th scope="col">Mapped</th><th scope="col">Direct</th>'
             '<th scope="col">Partial</th><th scope="col">Blocked</th>'
             '<th scope="col">Share of claims</th></tr></thead><tbody>'
             + ''.join(rows) + '</tbody></table></div></figure>')
    return section("mapping", "Which claims did reviewers map?",
                   f'Across {len(claims):,} mapped claims, reviewers distinguished the main conclusions '
                   'from claims that support or supplement them. Bars show the share of all mapped claims in each role.',
                   table)


def field_discrepancies(claims, papers, mark):
    checked, discrepant = Counter(), Counter()
    for claim in claims:
        if claim["coverage"] in ("direct", "partial"):
            name = papers[claim["paperId"]]["field"]
            checked[name] += 1
            discrepant[name] += int(claim["outcome"] == "discrepancy")
    rows = []
    for name, count in sorted(checked.items()):
        d = discrepant[name]
        rows.append(f'<tr><th scope="row">{escape(name)}</th><td>{count:,}</td><td>{d:,}</td>'
                    f'<td>{d / count:.1%}</td><td class="track">{mark(d, count, "coral")}</td></tr>')
    table = ('<figure><figcaption class="figure-title">Discrepancies among directly or partially checked claims</figcaption>'
             '<div class="table-wrap"><table class="count-table field-table"><thead><tr>'
             '<th scope="col">Field</th><th scope="col">Checked claims</th>'
             '<th scope="col">With a discrepancy</th><th scope="col">Share</th><th scope="col">0–100%</th>'
             '</tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div></figure>')
    return section("field-discrepancies", "Where did checks find discrepancies?",
                   'Each rate divides claim checks with a discrepancy by the checked claims in that field. '
                   'Differences across fields reflect the selected papers, the mapped claims and the evidence reviewers could reach.',
                   table)


def citation_scatter(findings, papers):
    grouped = defaultdict(Counter)
    for item in findings:
        grouped[item["grade"]][papers[item["paperId"]].get("citations")] += 1
    positives = [n for cell in grouped.values() for n in cell if n and n > 0]
    end = max(1, ceil(log10(max(positives, default=1))))
    ticks = []
    for power in range(end + 1):
        label = f'{10 ** power:,}' if power < 3 else (f'{10 ** (power - 3)}k' if power < 6 else f'{10 ** (power - 6)}m')
        tick_class = ' class="intermediate"' if power not in (0, 3, end) else ''
        ticks.append(f'<span{tick_class} style="left:{power / end * 100}%">{label}</span>')
    rows = []
    for grade in range(1, 11):
        counts = grouped[grade]
        band = "Local" if grade <= 4 else "Material" if grade <= 7 else "Critical"
        points = []
        for citations, count in sorted((n, m) for n, m in counts.items() if n and n > 0):
            # Spread records within the grade stripe; citation coordinates remain exact.
            x = log10(citations) / end * 100
            for i in range(count):
                y = 12 + ((citations * 37 + i * 61) % 77)
                points.append(f'<circle cx="{x:.6f}%" cy="{y}%" r="1.55"/>')
        positive_count = sum(n for k, n in counts.items() if k and k > 0)
        rows.append(f'<tr data-band="{band}"><th scope="row">{grade}</th><td>{sum(counts.values()):,}</td>'
                    f'<td class="plot-cell"><svg class="scatter-strip" role="img" aria-label="{positive_count:,} findings with positive citation counts" '
                    f'style="background-size:{100/end:.9f}% 100%" width="100%" height="22" fill="currentColor">'
                    + ''.join(points) + f'</svg></td><td>{counts[0]:,}</td><td>{counts[None]:,}</td></tr>')
    return ('<figure class="scatter-figure"><figcaption class="figure-title">Finding grade and the paper’s OpenAlex citation count</figcaption>'
            '<div class="table-wrap"><table class="scatter"><thead><tr><th scope="col">Grade</th>'
            '<th scope="col">Findings</th><th scope="col">Positive citation count, log scale'
            '<div class="scatter-axis" aria-hidden="true">' + ''.join(ticks) + '</div></th><th scope="col">Zero</th>'
            '<th scope="col">No count</th></tr></thead><tbody>' + ''.join(rows) +
            '</tbody></table></div><p class="note">Each dot represents a finding. Repeated findings on a paper share its citation count and dots can overlap. '
            'The last two columns count findings on papers with zero citations or without a verified count. Citation counts reflect the November 2026 OpenAlex snapshot.</p></figure>')


def render_analysis(register, mark):
    """Use the page’s native screened-rectangle mark(value, maximum, ink) renderer."""
    papers = {p["id"]: p for p in register["papers"]}
    claims = register["claims"]
    findings = register["findings"]
    total = len(findings)
    severities = Counter(f["severity"] for f in findings)
    issues = Counter(f["issueType"] for f in findings)
    impacts = Counter(f["impact"] for f in findings)
    priority = Counter(f["novelty"] for f in findings)
    band_figure = distributions("Findings in each severity band",
                                [(f"{name} · {grades}", severities[name], ink) for name, grades, ink in BANDS], total, mark)
    severity = section("severity", "How severe were the findings?",
                       f'The {total:,} accepted findings include errors in publications, released materials and downstream uses. '
                       'A grade measures the consequence for the specific claim or object affected.',
                       band_figure + citation_scatter(findings, papers))
    issue_fig = distributions('Type of error', [(register["issueTypes"][key]["label"], n, "cobalt")
                                                  for key, n in issues.most_common()], total, mark)
    impact_fig = distributions('Effect on the claim or object', [(IMPACTS[key], n, "red") for key, n in impacts.most_common()],
                               total, mark)
    classification = section("issue-impact", "What changed after a check?",
                             f'Each of the {total:,} findings has one issue type and one impact. '
                             'Each chart counts findings across all three scopes and uses the same scale.',
                             '<div class="two">' + issue_fig + impact_fig + '</div>')
    novelty = section("prior-disclosure", "Had others reported the error?",
                      'Reviewers recorded earlier reports separately from severity. A search can locate an earlier diagnosis '
                      'or leave priority unresolved. A search with no prior report found still depends on the sources searched.',
                      distributions(f'Prior disclosure for {total:,} accepted findings',
                                    [(label, priority[code], ink) for (code, label), ink in zip(PRIOR.items(), ("cobalt", "coral", "red"))],
                                    total, mark))
    return ''.join((mapping(claims, mark), field_discrepancies(claims, papers, mark), severity, classification, novelty))
