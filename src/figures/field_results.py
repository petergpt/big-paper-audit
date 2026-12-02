"""Show how many audited papers had a serious publication finding in each field."""

from collections import Counter
from html import escape


def label(x, y, value, size, *, bold=False, anchor="start"):
    weight = ' font-weight="700"' if bold else ""
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}"{weight}>'
        f'{escape(str(value))}</text>'
    )


def render(register, mobile=False):
    affected = {
        finding["paperId"] for finding in register["findings"]
        if finding["scopeType"] == "publication" and finding["grade"] >= 5
    }
    totals = Counter(paper["field"] for paper in register["papers"])
    counts = Counter(paper["field"] for paper in register["papers"] if paper["id"] in affected)
    rows = [(field, counts[field], total) for field, total in sorted(totals.items())]

    width = 320 if mobile else 900
    height = (180 + 52 * len(rows)) if mobile else (150 + 43 * len(rows))
    margin = 12 if mobile else 26
    bar_x, bar_width = (12, 136) if mobile else (356, 272)
    title = "Papers with a serious publication error"
    description = (
        "Papers with at least one grade 5–10 publication finding, counted once per paper. "
        + ". ".join(f"{field}, {n} of {total} ({n / total:.1%})" for field, n, total in rows)
        + ". All percentages describe the selected audit roster."
    )
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{title}</title><desc id="desc">{escape(description)}</desc>',
        '<defs><pattern id="ink" width="7" height="7" patternUnits="userSpaceOnUse">'
        '<rect width="7" height="7" fill="#f07962"/>'
        '<path d="M1 1h.01m3.5 3.5h.01" stroke="#b53a30" stroke-width="1.7" '
        'stroke-linecap="round"/></pattern></defs>',
        f'<rect width="{width}" height="{height}" fill="#fff1dd"/>',
        '<g font-family="Arial, Helvetica, sans-serif" fill="#253fa2">',
    ]
    if mobile:
        svg.extend([
            label(margin, 32, "Papers with a serious", 24, bold=True),
            label(margin, 59, "publication error", 24, bold=True),
            label(margin, 86, "At least one grade 5–10 finding.", 17),
            label(margin, 109, "Share of the selected papers in each field.", 15),
            label(bar_x, 140, "0%", 14),
            label(bar_x + bar_width, 140, "100%", 14, anchor="end"),
            label(306, 140, "Affected / audited", 15, anchor="end"),
        ])
    else:
        svg.extend([
            label(margin, 46, title, 36, bold=True),
            label(margin, 79, "At least one grade 5–10 finding. Each paper counts once within its field.", 21),
            label(margin, 123, "Field", 18, bold=True),
            label(bar_x, 123, "0%", 16),
            label(bar_x + bar_width, 123, "100%", 16, anchor="end"),
            label(708, 123, "Share", 18, bold=True, anchor="end"),
            label(874, 123, "Affected / audited", 18, bold=True, anchor="end"),
        ])

    for index, (field, n, total) in enumerate(rows):
        if mobile:
            top = 168 + 52 * index
            svg.append(label(margin, top, field, 16.5, bold=True))
            y, bar_y, bar_height = top + 23, top + 11, 10
            share_x, count_x, value_size = 213, 306, 17
        else:
            y = 162 + 43 * index
            svg.append(label(margin, y, field, 18))
            bar_y, bar_height = y - 14, 16
            share_x, count_x, value_size = 708, 874, 20
        svg.extend([
            f'<rect x="{bar_x}" y="{bar_y}" width="{bar_width}" height="{bar_height}" fill="#efdfce"/>',
            f'<rect x="{bar_x}" y="{bar_y}" width="{bar_width * n / total:.2f}" '
            f'height="{bar_height}" fill="url(#ink)"/>',
            label(share_x, y, f"{n / total:.1%}", value_size, bold=True, anchor="end"),
            label(count_x, y, f"{n} / {total}", value_size, anchor="end"),
        ])
    svg.append("</g></svg>")
    return "\n".join(svg) + "\n"
