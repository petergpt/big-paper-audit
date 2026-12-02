"""Draw the extent of claim checks for each role in the public register."""

from collections import Counter
from html import escape

ROLES = {
    "central": "Central claims",
    "key_support": "Key support",
    "supplementary": "Supplementary",
}
PAPER = "#fff1dd"
COBALT = "#253fa2"
COVERAGE_INKS = {
    "direct": (COBALT, PAPER),
    "partial": ("#f07962", "#b53a30"),
    "blocked": ("#b53a30", PAPER),
}


def render(register, mobile=False):
    """Return a stand-alone SVG with within-role shares and exact counts."""
    counts = {role: Counter() for role in ROLES}
    for claim in register["claims"]:
        status = claim["coverage"]
        if status not in COVERAGE_INKS:
            raise ValueError(f"Unknown claim coverage: {status}")
        counts[claim["role"]][status] += 1

    width, height = (320, 421) if mobile else (900, 417)
    margin = 14 if mobile else 32
    bar_width = width - 2 * margin
    title_y, subtitle_y = (35, 64) if mobile else (54, 88)
    title_size, subtitle_size = (24, 16) if mobile else (40, 22)
    title = "How far did checks go?"
    total = len(register["claims"])
    descriptions = [
        f"{label}: " + ", ".join(f"{counts[role][s]:,} {s}" for s in COVERAGE_INKS) + "."
        for role, label in ROLES.items()
    ]
    descriptions.append("Each bar gives the share within that claim role.")
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{title}</title>',
        f'<desc id="desc">{escape(" ".join(descriptions))}</desc>',
        '<defs>',
    ]
    for status, (base, ink) in COVERAGE_INKS.items():
        parts.append(
            f'<pattern id="{status}" width="8" height="8" patternUnits="userSpaceOnUse">'
            f'<rect width="8" height="8" fill="{base}"/>'
            f'<path d="M2 2h.01m4 4h.01" stroke="{ink}" stroke-width="2" stroke-linecap="round"/>'
            '</pattern>'
        )
    parts.extend([
        '</defs>',
        f'<rect width="{width}" height="{height}" fill="{PAPER}"/>',
        f'<g font-family="Arial, Helvetica, sans-serif" fill="{COBALT}">',
        f'<text x="{margin}" y="{title_y}" font-size="{title_size}" font-weight="700">{title}</text>',
        f'<text x="{margin}" y="{subtitle_y}" font-size="{subtitle_size}">'
        f'{total:,} mapped claims · Share within role</text>',
    ])
    label_x = (14, 119, 224) if mobile else (32, 327, 622)
    row_y = 106 if mobile else 136
    bar_height = 15 if mobile else 20
    role_size, detail_size = (19, 17) if mobile else (26, 21)
    for role, label in ROLES.items():
        row = counts[role]
        row_total = sum(row.values())
        parts.extend([
            f'<text x="{margin}" y="{row_y}" font-size="{role_size}" font-weight="700">{label}</text>',
            f'<text x="{width-margin}" y="{row_y}" font-size="{detail_size}" text-anchor="end">'
            f'{row_total:,} claims</text>',
        ])
        x = margin
        for status, value_x in zip(COVERAGE_INKS, label_x):
            span = bar_width * row[status] / row_total if row_total else 0
            parts.append(
                f'<rect x="{x:.3f}" y="{row_y+10}" width="{span:.3f}" '
                f'height="{bar_height}" fill="url(#{status})"/>'
            )
            x += span
            y = row_y + bar_height + 33
            parts.append(
                f'<rect x="{value_x}" y="{y-10}" width="8" height="8" fill="{COVERAGE_INKS[status][0]}"/>'
            )
            if mobile:
                parts.extend([
                    f'<text x="{value_x+12}" y="{y}" font-size="19" font-weight="700">{row[status]:,}</text>',
                    f'<text x="{value_x+12}" y="{y+21}" font-size="{detail_size}">{status.capitalize()}</text>',
                ])
            else:
                parts.append(f'<text x="{value_x+12}" y="{y}" font-size="{detail_size}">{row[status]:,} {status}</text>')
        row_y += 116 if mobile else 103
    parts.append('</g></svg>')
    return '\n'.join(parts) + '\n'
