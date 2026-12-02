"""Render the distribution of issue types among the audit's accepted findings."""

from collections import Counter
from html import escape
from textwrap import wrap


def render(register, mobile=False):
    counts = Counter(finding["issueType"] for finding in register["findings"])
    total = sum(counts.values())
    categories = sorted(register["issueTypes"].items(), key=lambda item: (-counts[item[0]], item[0]))
    if counts.keys() - register["issueTypes"].keys():
        raise ValueError("A finding refers to an unknown issue type.")

    width = 320 if mobile else 900
    margin = 14 if mobile else 30
    bar_x = margin if mobile else 447
    bar_width = 153 if mobile else 235
    rows = []
    descriptions = []
    y = 115 if mobile else 145

    for key, category in categories:
        label = category["label"]
        count = counts[key]
        share = count / total if total else 0
        descriptions.append(f"{label}: {count:,} ({share:.1%}).")

        if mobile:
            for line in wrap(label, width=30):
                rows.append(f'<text x="{margin}" y="{y}" font-size="19">{escape(line)}</text>')
                y += 21
            bar_y = y - 11
            rows.append(f'<text x="{width - margin}" y="{y}" text-anchor="end" font-size="17" font-weight="bold">{count:,} ({share:.1%})</text>')
            y += 28
        else:
            rows.append(f'<text x="{margin}" y="{y}" font-size="18">{escape(label)}</text>')
            rows.append(f'<text x="775" y="{y}" text-anchor="end" font-size="20" font-weight="bold">{count:,}</text>')
            rows.append(f'<text x="870" y="{y}" text-anchor="end" font-size="19">{share:.1%}</text>')
            bar_y = y - 13
            y += 38
        rows.append(f'<rect x="{bar_x}" y="{bar_y}" width="{bar_width}" height="10" fill="#ede0cc"/>')
        if count:
            rows.append(f'<rect x="{bar_x}" y="{bar_y}" width="{bar_width * share:.3f}" height="10" fill="url(#ink)"/>')

    height = y - (10 if mobile else 14)
    desc = " ".join(descriptions)
    if mobile:
        heading = [
            '<text x="14" y="34" font-size="25" font-weight="bold">Types of audit findings</text>',
            f'<text x="14" y="62" font-size="17">{total:,} accepted findings across</text>',
            '<text x="14" y="82" font-size="17">papers, releases and downstream uses.</text>',
        ]
    else:
        heading = [
            '<text x="30" y="48" font-size="35" font-weight="bold">Types of audit findings</text>',
            f'<text x="30" y="77" font-size="20">{total:,} accepted findings across publications, releases and downstream uses.</text>',
            '<g font-size="16" font-weight="bold"><text x="30" y="110">Issue type</text>'
            '<text x="447" y="110">Share of all findings</text>'
            '<text x="775" y="110" text-anchor="end">Findings</text>'
            '<text x="870" y="110" text-anchor="end">Share</text></g>',
            '<path d="M30 120h840" stroke="#253fa2" stroke-opacity=".4"/>',
        ]
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        '<title id="title">Types of audit findings</title>',
        f'<desc id="desc">Each of {total:,} accepted findings has one issue type. {escape(desc)}</desc>',
        '<defs><pattern id="ink" width="7" height="7" patternUnits="userSpaceOnUse"><rect width="7" height="7" fill="#253fa2"/>'
        '<circle cx="2" cy="2" r=".8" fill="#fff1dd"/><circle cx="5.5" cy="5.5" r=".8" fill="#fff1dd"/></pattern></defs>',
        f'<rect width="{width}" height="{height}" fill="#fff1dd"/>',
        '<g font-family="Arial, Helvetica, sans-serif" fill="#253fa2">',
        *heading, *rows, '</g></svg>', ''
    ])
