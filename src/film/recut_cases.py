"""Five animated charts. Cue times are relative to the start of each narration clip."""
from functools import lru_cache
from math import cos, log10, pi, sin

from PIL import Image, ImageColor, ImageDraw

if __package__:
    from .film_style import BG, FG, GOLD, MINT, MUTED, RULE, face
else:
    from film_style import BG, FG, GOLD, MINT, MUTED, RULE, face


_SIZE = (1280, 720)
_LEFT, _RIGHT = 64, 1216
# Masthead, short citation, comparison and voice duration, in film order.
_CASES = {
    500: ("Ecology", ("The global biomass of wild mammals",),
          "Greenspoon et al. · 2023", "Do sheep outweigh all wild mammals?", 13.534286),
    22: ("Economics", ("The Next Generation of the Penn World Table",),
         "Feenstra, Inklaar & Timmer · 2015", "Earlier growth in a three-country test", 12.454558),
    164: ("Social science", ("How the Chinese Government Fabricates Social Media Posts",
                             "for Strategic Distraction, Not Engaged Argument"),
          "King, Pan & Roberts · 2017", "Projected fabricated posts per year", 14.913016),
    67: ("Materials science", ("Computational Screening of All",
                               "Stoichiometric Inorganic Materials"),
         "Davies et al. · 2016", "Counting four-ion combinations", 11.366077),
    154: ("Astronomy", ("Evidence for a large exomoon orbiting Kepler-1625b",),
          "Teachey & Kipping · 2018", "Evidence for a distant moon", 10.581995),
}


def _text(d, x, baseline, value, size, role="body", color=FG, align="l"):
    d.text((x, baseline), value, font=face(size, role), fill=color, anchor=align+"s")


def _mix(a, b, p):
    return tuple(round(x + (y-x)*p) for x, y in zip(ImageColor.getrgb(a), ImageColor.getrgb(b)))


def _ease(t, start, end):
    p = max(0., min(1., (t-start)/(end-start)))
    return p*p*(3-2*p)


def _dot(d, x, y, r, color):
    d.ellipse((x-r, y-r, x+r, y+r), fill=color)


@lru_cache(maxsize=5)
def _masthead(case):
    field, paper, byline, comparison, _ = _CASES[case]
    im = Image.new("RGB", _SIZE, BG)
    d = ImageDraw.Draw(im)
    _text(d, _LEFT, 83, field, 45, "title", MINT)
    for index, line in enumerate(reversed(paper)):
        _text(d, 493, 66 - 29*index, line, 25, "label")
    _text(d, 493, 99, byline, 25, color=MUTED)
    d.line((_LEFT, 124, _RIGHT, 124), fill=RULE, width=2)
    _text(d, _LEFT, 204, comparison, 52, "title")
    return im


def _stat(d, x, y, label, number, color, p=1., unit=""):
    """A fixed left edge and baseline for each reading, including its unit."""
    if p == 0:
        return
    rise = round(9*(1-p))
    y += rise
    _text(d, x, y, label, 30, "label", _mix(BG, FG, p))
    ink = _mix(BG, color, p)
    _text(d, x-3, y+83, number, 89, "number", ink)
    if unit:
        advance = face(89, "number").getlength(number)
        _text(d, x+advance+9, y+82, unit, 38, "label", ink)


def _ecology(im, t):
    d = ImageDraw.Draw(im)
    p = _ease(t, 5.39, 8.44)
    total = _ease(t, 8.03, 8.87)
    x, scale = 359, 10.2
    _text(d, _RIGHT, 270, "Million tonnes", 28, "label", MUTED, "r")
    _text(d, _LEFT, 344, "Sheep", 38, "label")
    _text(d, _LEFT, 465, "Wild mammals", 38, "label")
    land_end = round(x+22.44*scale)
    marine_end = round(land_end+39*scale*p)
    d.rectangle((x, 312, round(x+38.9*scale), 348), fill=GOLD)
    d.rectangle((x, 433, land_end, 469), fill=MINT)
    if marine_end > land_end+2:
        d.rectangle((land_end+3, 433, marine_end, 469), fill=MINT)
    _text(d, _RIGHT, 351, "38.9", 78, "number", GOLD, "r")
    _text(d, _RIGHT, 473, "61.44", 78, "number", _mix(BG, MINT, total), "r")
    _text(d, x, 516, "Land  22.44", 29, "label")
    _text(d, land_end+11, 516, "Marine  39", 29, "label", _mix(BG, FG, p))


def _economics(im, t):
    d = ImageDraw.Draw(im)
    p = _ease(t, 7.60, 11.35)
    ink = _mix(GOLD, MINT, p)
    start, end = 280, 995
    low, high = 448, 337
    y = round(low-(low-high)*p)
    # A paired slope chart: the same country's earlier growth under two surveys.
    d.line((start, low, end, low), fill=RULE, width=2)
    if y < low:
        d.line((end, y, end, low), fill=RULE, width=2)
    _text(d, _LEFT, 268, "Same country, same domestic records", 29, "label", MUTED)
    # Antialias the inclined stroke without supersampling the type.
    chart = Image.new("RGBA", ((end-start+24)*3, (low-high+24)*3))
    pen = ImageDraw.Draw(chart)
    pen.line((36, (low-high+12)*3, (end-start+12)*3, (y-high+12)*3), fill=ink, width=12)
    chart = chart.resize((end-start+24, low-high+24), Image.Resampling.LANCZOS)
    im.paste(chart, (start-12, high-12), chart)
    _dot(d, start, low, 10, GOLD)
    _dot(d, end, y, 10, ink)
    _text(d, start, low-25, "0%", 88, "number", GOLD, "m")
    reveal = _ease(t, 10.1, 11.55)
    _text(d, end, y-23, "19.98%", 85, "number", _mix(BG, MINT, reveal), "m")
    _text(d, start, 525, "Original price survey", 32, "label", align="m")
    _text(d, end, 525, "New survey abroad", 32, "label", align="m")


def _social(im, t):
    d = ImageDraw.Draw(im)
    p = _ease(t, 8.45, 13.38)
    _stat(d, _LEFT, 277, "Published projection", "448", GOLD, unit="million")
    _stat(d, _LEFT, 449, "Same provincial user count", "328", MINT,
          _ease(t, 12.18, 13.65), unit="million")
    # Four rows of fourteen cells represent 448 million in total (8 million per cell).
    # Recede in reading order from the outside, leaving the original outline in place.
    for i in range(56):
        col, row = divmod(i, 4)
        x, y = 580+46*col, 278+65*row
        weight = max(0., min(1., 56-15*p-i))
        # Re-ink retained cells in a short wave as the projection changes.
        recolor = min(1., max(0., 2.4*p - .024*i))
        color = "#%02x%02x%02x" % _mix(GOLD, MINT, recolor)
        fill = _mix(BG, color, weight)
        edge = _mix(RULE, color, weight)
        d.rounded_rectangle((x, y, x+37, y+39), radius=6,
                            fill=fill, outline=edge, width=2)
        d.polygon(((x+7, y+37), (x+7, y+47), (x+18, y+37)), fill=edge)
        if weight > 0:
            d.line((x+8, y+14, x+29, y+14), fill=BG, width=2)
            d.line((x+8, y+22, x+22, y+22), fill=BG, width=2)


def _materials(im, t):
    d = ImageDraw.Draw(im)
    _stat(d, _LEFT, 277, "Including repeat entries", "32.38", GOLD, unit="billion")
    _stat(d, _LEFT, 449, "Each combination and ratio once", "5.66", MINT,
          _ease(t, 8.75, 10.22), unit="billion")
    # Identical four-symbol records gather into one registered impression.
    stack = _ease(t, 7.45, 9.98)
    ink = _mix(GOLD, MINT, stack)
    for n in (-1, 1, 0):
        cx = 924 + round(n * 63*(1-stack))
        cy = 403 + round(n * 106*(1-stack))
        d.rounded_rectangle((cx-189, cy-40, cx+189, cy+40), radius=12,
                            fill=BG, outline=ink, width=3)
        _dot(d, cx-127, cy, 21, ink)
        d.rounded_rectangle((cx-62, cy-19, cx-24, cy+19), radius=3, fill=ink)
        d.polygon(((cx+42, cy-24), (cx+64, cy+18), (cx+20, cy+18)), fill=ink)
        d.polygon(((cx+126, cy-25), (cx+151, cy), (cx+126, cy+25), (cx+101, cy)), fill=ink)


@lru_cache(maxsize=1)
def _orbit():
    """Diagram of the candidate system. Engraved bands follow the planet's limb."""
    w, h = 448, 294
    art = Image.new("RGB", (2*w, 2*h), BG)
    d = ImageDraw.Draw(art)
    cx, cy, r = w, h, 179
    orbit = []
    for i in range(241):
        a = 2*pi*i/240
        u, v = 424*cos(a), 117*sin(a)
        orbit.append((cx+.965*u+.26*v, cy-.26*u+.965*v))
    d.line(orbit, fill=MUTED, width=4)
    disc = Image.new("RGB", art.size, MINT)
    bands = ImageDraw.Draw(disc)
    for yoff, width in ((-143, 6), (-88, 26), (-52, 5), (-11, 10), (21, 21), (87, 6), (113, 13)):
        bands.arc((cx-343, cy+yoff-213, cx+331, cy+yoff+41), 0, 180,
                  fill=_mix(MINT, BG, .37), width=width)
    mask = Image.new("L", art.size)
    ImageDraw.Draw(mask).ellipse((cx-r, cy-r, cx+r, cy+r), fill=255)
    art.paste(disc, (0, 0), mask)
    d.line(orbit[:121], fill=FG, width=4)
    _dot(d, *orbit[12], 31, GOLD)
    return art.resize((w,h), Image.Resampling.LANCZOS)


def _astronomy(im, t):
    im.paste(_orbit(), (_LEFT, 252))
    d = ImageDraw.Draw(im)
    p = _ease(t, 5.75, 9.20)
    # Each tick is one decade of model evidence, measured from equal support.
    left, span, axis = 554, 596, 401
    a = left+span*log10(7369)/4
    b = left+span*log10(27)/4
    now = round(a+(b-a)*p)
    d.line((left, axis, left+span, axis), fill=RULE, width=3)
    for i, label in enumerate(("1", "10", "100", "1,000", "10,000")):
        x = left + span*i/4
        d.line((x, axis+1, x, axis+12), fill=MUTED, width=2)
        if i in (0, 4):
            _text(d, x, axis+46, label + ":1", 25, color=MUTED, align="m")
    _text(d, a+32, 280, "Published", 30, "label", align="r")
    _text(d, a+36, 361, "7,369:1", 82, "number", GOLD, "r")
    d.line((a, 372, a, axis), fill=GOLD, width=2)
    d.line((now, axis, a, axis), fill=MINT, width=5)
    _dot(d, a, axis, 8, GOLD)
    _dot(d, now, axis, 10, _mix(GOLD, MINT, p))
    reveal = _ease(t, 8.45, 9.62)
    _text(d, b, 522, "27:1", 76, "number", _mix(BG, MINT, reveal), "m")
    _text(d, b, 561, "Final run", 30, "label", _mix(BG, FG, reveal), "m")
    _text(d, 288, 558, "Moon vs. timing-only model", 27, "label", align="m")


_RENDER = {500: _ecology, 22: _economics, 164: _social, 67: _materials, 154: _astronomy}


def render_case(finding_id: int, elapsed: float, duration: float) -> Image.Image:
    """Return an independent RGB frame with the subtitle lane (y ≥ 594) clear."""
    if duration <= 0:
        raise ValueError("duration must be positive")
    if finding_id not in _CASES:
        raise ValueError(f"Unknown case {finding_id}")
    voice_time = min(1., max(0., elapsed / duration)) * _CASES[finding_id][-1]
    im = _masthead(finding_id).copy()
    _RENDER[finding_id](im, voice_time)
    return im
