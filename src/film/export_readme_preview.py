"""Extract the GitHub README preview from the released film with FFmpeg.

Run from the repository root: python3 src/film/export_readme_preview.py
The silent GIF plays the ten seconds from 0:04 to 0:14 once.
The still shows the last sampled frame of that excerpt.
"""

import argparse
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[2]
START = 4
SECONDS = 10
FPS = 10
WIDTH = 960


def export(movie, output, ffmpeg):
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output) as scratch:
        stage = Path(scratch)
        decode = [ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error"]
        frames = f"fps={FPS},scale={WIDTH}:-1:flags=lanczos"
        palette = (f"[0:v]{frames},split[colors][frames];"
                   "[colors]palettegen=max_colors=96:reserve_transparent=1[palette];"
                   "[frames][palette]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle")
        # Limit decoder input as well as output so palette selection uses only the excerpt.
        subprocess.run(decode + ["-ss", str(START), "-t", str(SECONDS), "-i", str(movie),
                                 "-an", "-filter_complex", palette, "-loop", "-1",
                                 str(stage / "film-preview.gif")], check=True)
        # Extract the displayed GIF frame to keep the reduced-motion image identical.
        subprocess.run(decode + ["-i", str(stage / "film-preview.gif"),
                                 "-vf", f"select=eq(n\\,{SECONDS * FPS - 1})",
                                 "-frames:v", "1", str(stage / "film-poster.png")], check=True)
        for name in ("film-preview.gif", "film-poster.png"):
            (stage / name).replace(output / name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "media/readme/science-reporter-one-take.mp4")
    parser.add_argument("--output", type=Path, default=ROOT / "media/readme")
    parser.add_argument("--ffmpeg", default="ffmpeg")
    args = parser.parse_args()
    export(args.input, args.output, args.ffmpeg)
