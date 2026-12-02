"""Typography and colours shared by the launch film's animated scenes."""
from functools import lru_cache
from pathlib import Path

from PIL import ImageFont

BG, FG = "#151d27", "#f2ede1"
MINT, GOLD, RED = "#99d2bf", "#d8b77f", "#f18691"
MUTED, RULE = "#a6b0b9", "#46505b"


@lru_cache(maxsize=48)
def _font(size, serif=False):
    face = "serif.ttf" if serif else "dm.ttf"
    return ImageFont.truetype(str(Path(__file__).with_name("film-assets") / face), size)
