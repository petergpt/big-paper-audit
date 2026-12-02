"""Draw the field guide's decade cohorts and highest finding severity per paper."""

from collections import Counter, defaultdict
from html import escape

BANDS = ("No finding", "Local", "Material", "Critical")
COLORS = ("#c5c8da", "#253fa2", "#f07962", "#b53a30")


def _text(x, y, text, size, *, bold=False, anchor="start"):
    weight = ' font-weight="700"' if bold else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}"{weight}>'
            f'{escape(str(text))}</text>')


def render(register, mobile=False):
    highest = defaultdict(int)
    for finding in register["findings"]:
        paper_id = finding["paperId"]
        highest[paper_id] = max(highest[paper_id], finding["grade"])

    decades = defaultdict(Counter)
    for paper in register["papers"]:
        grade = highest[paper["id"]]
        band = "Critical" if grade >= 8 else "Material" if grade >= 5 else "Local" if grade else "No finding"
        decades[paper["year"] // 10 * 10][band] += 1
    peak = max((sum(row.values()) for row in decades.values()), default=1)

    width = 320 if mobile else 900
    margin = 12 if mobile else 32
    first_row, row_gap = (170, 28) if mobile else (154, 28)
    height = first_row + row_gap * len(decades) + 26
    bar_x, bar_width = (79, 174) if mobile else (143, 315)
    bar_h = 10 if mobile else 13
    total_x = width - margin
    title = "When were the papers published?"
    desc = [
        "Each decade totals the selected papers, grouped by their highest accepted finding across "
        "publications, releases and downstream use. All bars use the same paper-count scale."
    ]
    for decade, row in sorted(decades.items()):
        desc.append(f"{decade}s, {row.total()} papers: " + ", ".join(
            f"{row[band]} {band.lower()}" for band in BANDS) + ".")
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{title}</title><desc id="desc">{escape(" ".join(desc))}</desc>',
        '<defs>',
    ]
    for i, (base, ink) in enumerate(zip(COLORS, ("#253fa2", "#fff1dd", "#b53a30", "#fff1dd"))):
        svg.append(f'<pattern id="band{i}" width="7" height="7" patternUnits="userSpaceOnUse">'
                   f'<rect width="7" height="7" fill="{base}"/><circle cx="2" cy="2" r=".9" '
                   f'fill="{ink}"/></pattern>')
    svg.extend(['</defs>', f'<rect width="{width}" height="{height}" fill="#fff1dd"/>',
                '<g font-family="Arial, Helvetica, sans-serif" fill="#253fa2">'])
    if mobile:
        svg.extend([_text(margin, 31, "Publication decade", 25, bold=True),
                    _text(margin, 58, "Highest finding per paper, all scopes.", 16.5)])
        for i, band in enumerate(BANDS):
            x, y = margin + (i % 2) * 151, 85 + (i // 2) * 25
            svg.append(f'<rect x="{x}" y="{y - 11}" width="13" height="12" fill="url(#band{i})"/>')
            svg.append(_text(x + 19, y, band, 17))
        svg.extend([_text(margin, 143, "Decade", 16, bold=True),
                    _text(total_x, 143, "Papers", 16, bold=True, anchor="end")])
    else:
        svg.extend([_text(margin, 46, title, 36, bold=True),
                    _text(margin, 79, "Audited papers by decade and highest accepted finding across all scopes.", 21),
                    _text(margin, 123, "Decade", 17, bold=True),
                    _text(bar_x, 123, "Number of papers", 17)])
        for i, (band, x) in enumerate(zip(BANDS, (528, 603, 685, 769))):
            svg.append(f'<rect x="{x - 28}" y="99" width="28" height="5" fill="url(#band{i})"/>')
            svg.append(_text(x, 123, band, 16, anchor="end"))
        svg.append(_text(total_x, 123, "Papers", 17, bold=True, anchor="end"))

    svg.append(f'<path d="M{margin} {first_row-20} H{total_x}" stroke="#253fa2" opacity=".4"/>')
    for index, (decade, row) in enumerate(sorted(decades.items())):
        y = first_row + index * row_gap
        svg.append(_text(margin, y, f"{decade}s", 17))
        x = bar_x
        for i, band in enumerate(BANDS):
            length = bar_width * row[band] / peak
            if length:
                svg.append(f'<rect x="{x:.3f}" y="{y - bar_h + 1}" width="{length:.3f}" '
                           f'height="{bar_h}" fill="url(#band{i})"/>')
            x += length
        if not mobile:
            for band, column in zip(BANDS, (528, 603, 685, 769)):
                svg.append(_text(column, y, row[band], 17, anchor="end"))
        svg.append(_text(total_x, y, row.total(), 18, bold=True, anchor="end"))
    note = "Only decades in the roster are shown."
    svg.extend([_text(margin, height - 15, note, 15 if mobile else 17), "</g></svg>"])
    return "\n".join(svg) + "\n"


def render_annual(register, mobile=False):
    """Plot one count for each calendar year on a linear axis, including zeros."""
    years = Counter(paper["year"] for paper in register["papers"])
    first, last = min(years), max(years)
    peak = max(years.values())
    peak_years = ", ".join(str(year) for year in sorted(years) if years[year] == peak)
    ceiling = max(10, ((peak + 9) // 10) * 10)
    left, right = (41, 305) if mobile else (70, 868)
    width = 320 if mobile else 900
    years_per_panel = 75 if mobile else last - first + 1
    starts = range(first, last + 1, years_per_panel)
    first_top, panel_gap = (111, 125) if mobile else (134, 220)
    plot_h = 82 if mobile else 172
    height = first_top + (len(starts) - 1) * panel_gap + plot_h + (60 if mobile else 68)
    total = sum(years.values())
    title = "Papers by publication year"
    desc = (f"{total:,} audited papers, {first}–{last}. Highest annual count: {peak_years} "
            f"({peak} papers). Yearly counts (omitted years have zero papers): "
            + "; ".join(f"{year}, {years[year]}" for year in sorted(years)) + ".")
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{title}</title><desc id="desc">{escape(desc)}</desc>',
        f'<rect width="{width}" height="{height}" fill="#fff1dd"/>',
        '<g font-family="Arial, Helvetica, sans-serif" fill="#253fa2">',
    ]
    margin = 12 if mobile else 32
    if mobile:
        svg.extend([_text(margin, 30, title, 23, bold=True),
                    _text(margin, 56, f"{total:,} papers from {first} to {last}", 17),
                    _text(margin, 80, f"Peak year: {peak_years} ({peak} papers)", 16, bold=True)])
    else:
        svg.extend([_text(margin, 45, title, 37, bold=True),
                    _text(margin, 81, f"{total:,} audited papers from {first} to {last}", 23),
                    _text(right, 81, f"Peak year: {peak_years} ({peak} papers)", 21,
                          anchor="end", bold=True)])

    spacing = (right - left) / years_per_panel
    for index, start in enumerate(starts):
        end = min(start + years_per_panel - 1, last)
        top = first_top + panel_gap * index
        baseline = top + plot_h
        end_x = left + spacing * (end - start + 1)
        for tick in (0, ceiling // 2, ceiling):
            y = baseline - tick * plot_h / ceiling
            svg.extend([f'<path d="M{left} {y:g} H{end_x:.2f}" stroke="#253fa2" '
                        f'opacity="{0.55 if tick == 0 else 0.18}"/>',
                        _text(left-7, y+4, tick, 14 if mobile else 17, anchor="end")])
        for year in range(start, end + 1):
            n = years[year]
            x = left + spacing * (year - start + 0.10)
            h = plot_h * n / ceiling
            color = "#b53a30" if n == peak else "#253fa2"
            svg.append(f'<rect data-year="{year}" data-count="{n}" x="{x:.3f}" '
                       f'y="{baseline-h:.3f}" width="{spacing*0.80:.3f}" height="{h:.3f}" '
                       f'fill="{color}"><title>{year}: {n} papers</title></rect>')
        if mobile:
            ticks = [start, 10 * round((start + end) / 20), end]
        else:
            ticks = [start, *(year for year in range(start+1, end) if year % 50 == 0), end]
        for year in ticks:
            if not start <= year <= end:
                continue
            x = left + spacing * (year - start + 0.5)
            svg.append(_text(x, baseline + (20 if mobile else 26), year,
                             15 if mobile else 18, anchor="middle"))

    svg.extend([_text(margin, height - 12, "Years without a bar have no audited papers.",
                      15 if mobile else 17), "</g></svg>"])
    return "\n".join(svg) + "\n"
