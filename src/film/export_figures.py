"""Export the README chart and five paper figures from the published audit and film."""

import argparse
from html import escape
import json
from pathlib import Path
import subprocess

from build_film import CASE_IDS, paper_data

ROOT = Path(__file__).resolve().parents[2]


def overview(papers):
    rows = [
        ("had at least one error", "any", "#253fa2", "#fff1dd"),
        ("had a serious error", "serious", "#f07962", "#b53a30"),
        ("had an error that undermined a main conclusion", "main", "#b53a30", "#fff1dd"),
    ]
    total = len(papers)
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="420" viewBox="0 0 900 420" role="img" aria-labelledby="title desc">',
        f'<title id="title">Big Paper Audit · {total:,} papers</title>',
        '<desc id="desc">Each row measures a subset of the same 1,000 papers on the same scale.</desc>',
        '<rect width="900" height="420" fill="#fff1dd"/>',
        '<g font-family="Arial, Helvetica, sans-serif" fill="#253fa2">',
        f'<text x="34" y="66" font-size="47" font-weight="700">We audited {total:,} papers.</text>',
    ]
    for i, (label, key, base, ink) in enumerate(rows):
        count = sum(p[key] for p in papers)
        y = 128 + i * 101
        parts += [
            f'<pattern id="ink{i}" width="8" height="8" patternUnits="userSpaceOnUse">'
            f'<rect width="8" height="8" fill="{base}"/><path d="M2 2h.01m4 4h.01" fill="none" stroke="{ink}" stroke-width="2" stroke-linecap="round"/></pattern>',
            f'<text x="35" y="{y}" font-size="34" font-weight="700">{count}</text>',
            f'<text x="116" y="{y}" font-size="26">{escape(label)}</text>',
            f'<rect x="36" y="{y+15}" width="{828*count/total:.2f}" height="25" fill="url(#ink{i})"/>',
        ]
    parts.append('<path d="M36 374h828" stroke="#253fa2"/><text x="36" y="401" font-size="18">0</text>'
                 f'<text x="864" y="401" text-anchor="end" font-size="18">{total:,} papers</text></g></svg>')
    return '\n'.join(parts) + '\n'


def export(ffmpeg):
    media = ROOT / "media"
    figures = media / "figures"
    figures.mkdir(exist_ok=True)
    rows = paper_data(json.loads((ROOT / "data/register.json").read_bytes()))
    (figures / "audit-overview.svg").write_text(overview(rows), encoding="utf-8")

    player = (media / "launch.html").read_text(encoding="utf-8")
    marker = "const filmData = "
    timeline, _ = json.JSONDecoder().raw_decode(player, player.index(marker) + len(marker))
    for fid, scene in zip(CASE_IDS, timeline["scenes"][1:-1], strict=True):
        # Two frames before each cut, the chart is settled and narration has finished.
        frame = scene["startFrame"] + scene["frames"] - 2
        subprocess.run([ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
                        "-i", str(media / "launch.mp4"), "-vf",
                        f"select=eq(n\\,{frame}),crop=iw:590:0:0",
                        "-frames:v", "1", str(figures / f"finding-{fid}.png")], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ffmpeg", default="ffmpeg")
    export(parser.parse_args().ffmpeg)
