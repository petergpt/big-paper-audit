"""Export the README overview charts and settled case figures from the film."""

import argparse
from html import escape
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from build_film import CASE_IDS, paper_data

ROOT = Path(__file__).resolve().parents[2]


# Both layouts plot the same nested paper counts on a common scale.
ROWS = (
    ("any", "#253fa2", "#fff1dd", "At least a minor error", ("At least a minor error",)),
    ("serious", "#f07962", "#b53a30", "Material or critical error", ("Material or critical error",)),
    ("main", "#b53a30", "#fff1dd", "Error undermined a main conclusion",
     ("Error undermined", "a main conclusion")),
)


def ink_pattern(i, base, ink):
    return (f'<pattern id="ink{i}" width="8" height="8" patternUnits="userSpaceOnUse">'
            f'<rect width="8" height="8" fill="{base}"/><path d="M2 2h.01m4 4h.01" fill="none" stroke="{ink}" stroke-width="2" stroke-linecap="round"/></pattern>')


def overview(papers):
    total = len(papers)
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="420" viewBox="0 0 900 420" role="img" aria-labelledby="title desc">',
        f'<title id="title">Big Paper Audit · {total:,} papers</title>',
        '<desc id="desc">Each row measures a subset of the same 1,000 papers on the same scale.</desc>',
        '<rect width="900" height="420" fill="#fff1dd"/>',
        '<g font-family="Arial, Helvetica, sans-serif" fill="#253fa2">',
        f'<text x="34" y="66" font-size="47" font-weight="700">We audited {total:,} papers.</text>',
    ]
    for i, (key, base, ink, label, _) in enumerate(ROWS):
        count = sum(p[key] for p in papers)
        y = 128 + i * 101
        parts += [
            ink_pattern(i, base, ink),
            f'<text x="35" y="{y}" font-size="34" font-weight="700">{count}</text>',
            f'<text x="116" y="{y}" font-size="26">{escape(label)}</text>',
            f'<rect x="36" y="{y+15}" width="{828*count/total:.2f}" height="25" fill="url(#ink{i})"/>',
        ]
    parts.append('<path d="M36 374h828" stroke="#253fa2"/><text x="36" y="401" font-size="18">0</text>'
                 f'<text x="864" y="401" text-anchor="end" font-size="18">{total:,} papers</text></g></svg>')
    return '\n'.join(parts) + '\n'


def mobile_overview(papers):
    total = len(papers)
    counts = [sum(p[key] for p in papers) for key, *_ in ROWS]
    description = "; ".join(f"{count} {' '.join(row[4])}" for row, count in zip(ROWS, counts))
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="320" height="288" viewBox="0 0 320 288" role="img" aria-labelledby="title desc">',
        f'<title id="title">Of {total:,} audited papers</title>',
        f'<desc id="desc">{escape(description)}. Each bar uses the same scale.</desc>',
        '<rect width="320" height="288" fill="#fff1dd"/>',
        '<g font-family="Arial, Helvetica, sans-serif" fill="#253fa2">',
        f'<text x="12" y="38" font-size="25" font-weight="700">Of {total:,} audited papers</text>',
    ]
    y = 79
    for i, ((_, base, ink, _, lines), count) in enumerate(zip(ROWS, counts)):
        parts.extend([ink_pattern(i, base, ink),
                      f'<text x="12" y="{y}" font-size="27" font-weight="700">{count}</text>'])
        for line_num, line in enumerate(lines):
            parts.append(f'<text x="68" y="{y + line_num * 21}" font-size="19">{escape(line)}</text>')
        bar_y = y + (len(lines) - 1) * 21 + 9
        parts.append(f'<rect x="12" y="{bar_y}" width="{296 * count / total:.2f}" height="13" fill="url(#ink{i})"/>')
        y = bar_y + 52
    parts.append('<path d="M12 257h296" stroke="#253fa2"/><text x="12" y="278" font-size="16">0</text>'
                 f'<text x="308" y="278" text-anchor="end" font-size="16">{total:,} papers</text></g></svg>')
    return '\n'.join(parts) + '\n'


def export(ffmpeg, finding=None):
    media = ROOT / "media"
    figures = media / "figures"
    figures.mkdir(exist_ok=True)
    player = (media / "launch.html").read_text(encoding="utf-8")
    marker = "const filmData = "
    timeline, _ = json.JSONDecoder().raw_decode(player, player.index(marker) + len(marker))
    case_scenes = [scene for scene in timeline["scenes"] if scene.get("findingId") is not None]
    if sorted(scene["findingId"] for scene in case_scenes) != sorted(CASE_IDS):
        raise ValueError(f"Expected one film scene for each finding in {CASE_IDS}")
    if finding is None:
        rows = paper_data(json.loads((ROOT / "data/register.json").read_bytes()))
        (figures / "audit-overview.svg").write_text(overview(rows), encoding="utf-8")
        (figures / "audit-overview-mobile.svg").write_text(mobile_overview(rows), encoding="utf-8")
    else:
        case_scenes = [scene for scene in case_scenes if scene["findingId"] == finding]
    for scene in case_scenes:
        fid = scene["findingId"]
        # Two frames before each cut, the chart is settled and narration has finished.
        frame = scene["startFrame"] + scene["frames"] - 2
        name = f"finding-{fid}.png"
        with TemporaryDirectory(dir=figures) as staging:
            output = Path(staging) / name
            subprocess.run([ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error",
                            "-abort_on", "empty_output", "-i", str(media / "launch.mp4"),
                            "-vf", f"select=eq(n\\,{frame}),crop=iw:590:0:0",
                            "-frames:v", "1", str(output)], check=True)
            output.replace(figures / name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--finding", type=int, choices=CASE_IDS, help="Export only this case figure")
    args = parser.parse_args()
    export(args.ffmpeg, args.finding)
