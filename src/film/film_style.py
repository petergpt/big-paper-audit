"""Typography and colours shared by the launch film's animated scenes."""
from functools import lru_cache
from pathlib import Path

from PIL import ImageFont

BG, FG = "#F7F5EE", "#19251F"
MINT, GOLD = "#006B5A", "#A33D28"
RED = GOLD
MUTED, RULE = "#57635C", "#D4D8CE"
CAPTION_BG, CAPTION_FG = FG, BG

_ASSETS = Path(__file__).resolve().with_name("film-assets")
# Original OFL fonts from google/fonts at 659809eda7ec80537c26fcc286990c183a71dab0.
_ROLES = {
    "display": ("Newsreader[opsz,wght].ttf", 490),
    "title": ("Geist[wght].ttf", 700),
    "number": ("Geist[wght].ttf", 550),
    "body": ("Geist[wght].ttf", 450),
    "label": ("Geist[wght].ttf", 600),
    "caption": ("SourceSans3[wght].ttf", 600),
}


@lru_cache(maxsize=48)
def face(size, role):
    """Return a shared Pillow font for the role at the requested pixel size."""
    filename, weight = _ROLES[role]
    font = ImageFont.truetype(str(_ASSETS / filename), size)
    axes = [weight, min(72, size)] if role == "display" else [weight]
    font.set_variation_by_axes(axes)
    return font


def _font(size, serif=False):
    """Map the legacy display-font flag to the title role."""
    return face(size, "title" if serif else "body")
