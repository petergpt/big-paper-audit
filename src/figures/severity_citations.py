"""Group accepted findings by their severity and the citation band of their paper."""

from collections import Counter
from html import escape
from math import sqrt

BANDS = (
    ("Under 1,000", "Under 1,000"),
    ("1,000–9,999", "1,000–9,999"),
    ("10,000+", "10,000+"),
    ("No verified OpenAlex count", "Unverified"),
)
SEVERITIES = (("Local", "1–4"), ("Material", "5–7"), ("Critical", "8–10"))
PAPER = "#fff1dd"
BLUE = "#253fa2"


def label(x, y, value, size, *, anchor="start", bold=False, color=BLUE):
    weight = ' font-weight="700"' if bold else ""
    return (f'<text x="{x:g}" y="{y:g}" font-size="{size:g}" text-anchor="{anchor}" '
            f'fill="{color}"{weight}>{escape(str(value))}</text>')


def cell_colors(count, maximum):
    # Square-root intensity keeps smaller counts visible across the wide range.
    strength = sqrt(count / maximum) if maximum else 0
    rgb = tuple(round(a + strength * (b - a))
                for a, b in zip((255, 241, 221), (37, 63, 162)))
    # For each cell choose the palette text with greater WCAG contrast.
    def luminance(channels):
        linear = [v / 3294.6 if v <= 10 else ((v / 255 + .055) / 1.055) ** 2.4
                  for v in channels]
        return sum(w * v for w, v in zip((.2126, .7152, .0722), linear))
    level = luminance(rgb) + .05
    dark_ratio = level / (.05 + luminance((18, 29, 74)))
    light_ratio = (1.05 / level)
    return "#%02x%02x%02x" % rgb, "#121d4a" if dark_ratio >= light_ratio else "#fff"


def render(register, mobile=False):
    papers = {p["id"]: p for p in register["papers"]}
    findings = register["findings"]
    counts = Counter((papers[f["paperId"]]["citationBand"], f["severity"]) for f in findings)
    if sum(counts[b, s] for b, _ in BANDS for s, _ in SEVERITIES) != len(findings):
        raise ValueError("Unrecognized citation band or severity")
    maximum = max(counts.values(), default=0)
    zero = sum(papers[f["paperId"]].get("citations") == 0 for f in findings)
    description = (
        f"{len(findings):,} accepted findings. Counts by paper citation band, in order of "
        "local, material and critical severity. " + ". ".join(
            name + ": " + ", ".join(f"{counts[band, s]:,}" for s, _ in SEVERITIES)
            for band, name in BANDS
        ) + f". {zero:,} findings on papers with a verified zero citation count."
    )
    width, height = (320, 365) if mobile else (900, 346)
    left, grid_x, column, row = (12, 113, 65, 36) if mobile else (26, 292, 188, 36)
    header_y, first_y = (113, 142) if mobile else (113, 140)
    title = "Finding severity and paper citations"
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{title}</title><desc id="desc">{escape(description)}</desc>',
        f'<rect width="{width}" height="{height}" fill="{PAPER}"/>',
        '<g font-family="Arial, Helvetica, sans-serif">',
    ]
    if mobile:
        parts += [label(left, 31, "Finding severity and", 24, bold=True),
                  label(left, 58, "paper citations", 24, bold=True),
                  label(left, 85, f"{len(findings):,} accepted findings", 17)]
    else:
        parts += [label(left, 46, title, 36, bold=True),
                  label(left, 79, f"{len(findings):,} accepted findings, grouped by citations to their paper.", 21)]
    parts.append(label(left, header_y, "Citations" if mobile else "Citations to the paper",
                       16 if mobile else 20, bold=True))
    for i, (severity, grades) in enumerate(SEVERITIES):
        x = grid_x + column * (i + .5)
        parts += [label(x, header_y, severity, 15 if mobile else 20, anchor="middle", bold=True),
                  label(x, header_y + 18, grades, 14 if mobile else 16, anchor="middle")]
    for j, (band, name) in enumerate(BANDS):
        y = first_y + j * row
        parts.append(label(left, y + 23, name, 16 if mobile else 20))
        for i, (severity, _) in enumerate(SEVERITIES):
            count = counts[band, severity]
            fill, text_color = cell_colors(count, maximum)
            x = grid_x + column * i
            parts.append(f'<rect x="{x}" y="{y}" width="{column - 2}" height="{row - 2}" fill="{fill}"/>')
            parts.append(label(x + (column - 2) / 2, y + 23, f"{count:,}", 19 if mobile else 21,
                               anchor="middle", bold=True, color=text_color))
    y = first_y + len(BANDS) * row
    parts += [f'<path d="M{left} {y+4} H{grid_x + 3*column-2}" stroke="{BLUE}"/>',
              label(left, y+30, "All findings", 16 if mobile else 20, bold=True)]
    for i, (s, _) in enumerate(SEVERITIES):
        parts.append(label(grid_x + column * (i + .5), y + 30,
                           f"{sum(counts[b, s] for b, _ in BANDS):,}",
                           19 if mobile else 21, anchor="middle", bold=True))
    note = f"Findings on papers with zero citations: {zero:,}."
    parts.append(label(left, y + 57, note, 15 if mobile else 17))
    parts.append("</g></svg>")
    return "\n".join(parts) + "\n"
