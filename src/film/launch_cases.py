"""Standalone Pillow renderer for the three launch-film cases.

Progress runs from 0 to 1 across the whole shot, including 1.15 seconds
before the voice and 1.20 seconds after it. No preceding frame is needed.
"""
from functools import lru_cache
from math import exp
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFont


BG, FG = "#151d27", "#f2ede1"
MINT, RED, GOLD = "#99d2bf", "#f18691", "#d8b77f"
MUTED, RULE = "#a6b0b9", "#46505b"
ASSETS = Path(__file__).with_name("film-assets")
LEAD, HOLD = 1.15, 1.20


def _beat(seconds, start, end):
    t = min(1., max(0., (seconds - start) / (end - start)))
    return t * t * (3 - 2 * t)


def _mix(a, b, fraction):
    return tuple(round(x + (y - x) * fraction)
                 for x, y in zip(ImageColor.getrgb(a), ImageColor.getrgb(b)))


@lru_cache(maxsize=40)
def _font(size, serif):
    return ImageFont.truetype(str(ASSETS / ("serif.ttf" if serif else "dm.ttf")), size)


def _text(d, x, y, label, size=24, color=FG, *, serif=False, anchor="lm", reveal=1.):
    if reveal > 0:
        fill = color if reveal == 1 else _mix(BG, color, reveal)
        d.text((x, y), label, font=_font(size, serif), fill=fill, anchor=anchor)


def _dot(d, x, y, r, color):
    d.ellipse((x-r, y-r, x+r, y+r), fill=color)


def _growth(d, s):
    _text(d, 64, 138, "Can a new price benchmark change earlier GDP growth?", 33)
    _text(d, 64, 209, "Price benchmarks", 32, serif=True)
    _text(d, 684, 209, "Measured growth in the example", 32, serif=True)
    d.line((632, 192, 632, 486), fill=RULE, width=1)

    # Each dot is a price observation. The old observations stay on screen.
    years = (("1996", 281), ("2005", 441), ("2011", 549))
    for year, x in years:
        _text(d, x, 271, year, 22, MUTED, anchor="mm")
    added = _beat(s, 12.82, 13.95)
    fixed = _beat(s, 8.48, 10.4)
    for row, name in enumerate(("Home country", "Second country", "Third country")):
        y = 326 + 56 * row
        _text(d, 64, y, name, 24, MINT if row == 0 else FG)
        d.line((281, y, 549, y), fill=RULE, width=2)
        for x in (281, 441) if row < 2 else (281,):
            _dot(d, x, y, 7, MINT if row == 0 else MUTED)
    if fixed:
        _text(d, 64, 492, "Home prices and quantities stay fixed.", 22, MINT, reveal=fixed)
    if added:
        _dot(d, 549, 438, 8, _mix(BG, GOLD, added))
        r = 8 + 15 * (1 - added)
        d.ellipse((549-r, 438-r, 549+r, 438+r), outline=_mix(BG, GOLD, added), width=2)

    x0, x1, base = 714, 1040, 423
    d.line((x0, base, x1, base), fill=RED, width=4)
    _text(d, x0, 465, "2003", 23, MUTED, anchor="mm")
    _text(d, x1, 465, "2004", 23, MUTED, anchor="mm")
    _text(d, x1+22, base, "0%", 42, RED, serif=True)
    change = _beat(s, 14.25, 16.95)
    if change:
        y = base - 130 * change
        d.line((x0, base, x1, y), fill=MINT, width=4)
        _dot(d, x1, y, 6, MINT)
        _text(d, x1+22, y, "19.98%", 47, MINT, serif=True,
              reveal=_beat(s, 16.1, 17.05))
    _dot(d, x1, base, 5, RED)
    _dot(d, x0, base, 6, FG)
    _text(d, 684, 255, "New prices abroad change the shared reference prices.", 21,
          GOLD, reveal=_beat(s, 13.35, 14.4))


def _selection(d, s):
    _text(d, 64, 138, "How often can a noise variable enter the model?", 33)
    _text(d, 64, 209, "Theorem 2", 32, serif=True)
    _text(d, 64, 266, "Chance of any false selection", 26)
    bound = _beat(s, 4.9, 6.45)
    _text(d, 60, 343, "5 in a billion", 75, RED, serif=True, reveal=bound)
    _text(d, 64, 406, "Total allowed at one billion observations", 22, MUTED, reveal=bound)
    d.line((548, 192, 548, 488), fill=RULE, width=1)

    _text(d, 596, 209, "One noise variable", 32, serif=True)
    _text(d, 596, 253, "Its score at the minimum permitted penalty", 23, MUTED)
    # The shaded area beyond ±1.774 is the probability of selection for both weights.
    cx, base, unit = 895, 421, 85
    def point(z):
        return (cx + z*unit, base - 135*exp(-z*z/2))

    d.line((600, base, 1190, base), fill=RULE, width=2)
    curve = [point(i/50) for i in range(-174, 175)]
    tail = _beat(s, 10.15, 13.35)
    if tail:
        for sign in (-1, 1):
            limit = 3.48 - (3.48 - 1.774) * tail
            path = [point(sign*(limit+(3.48-limit)*i/50)) for i in range(51)]
            d.polygon([(path[0][0], base), *path, (path[-1][0], base)],
                      fill=_mix(BG, GOLD, tail))
            x, y = point(sign*1.774)
            d.line((x, base+6, x, y-6), fill=_mix(BG, GOLD, tail), width=2)
    d.line(curve, fill=FG, width=3)
    _text(d, 596, 471, "7.6%", 55, GOLD, serif=True,
          reveal=_beat(s, 13.3, 14.7))
    _text(d, 720, 471, "of scores fall in the two selection tails.", 23, GOLD,
          reveal=_beat(s, 13.3, 14.7))


def _benchmark(d, s):
    _text(d, 64, 138, "Which method estimates the probabilities most accurately?", 33)
    _text(d, 64, 208, "Published comparison", 32, serif=True)
    replay = _beat(s, 10.24, 11.15)
    _text(d, 647, 208, "Equal budget, stated weights", 32, serif=True, reveal=replay)
    _text(d, 647, 250, "160 scalar draws each   ·   RMSE, smaller is better", 23, MUTED,
          reveal=replay)

    # The publication preferred both iterative methods. The left grouping
    # conveys this without assigning them a numerical published error.
    published = _beat(s, 7.32, 8.4)
    _text(d, 64, 266, "Favoured", 21, GOLD, reveal=published)
    _text(d, 64, 412, "Trailed", 21, MUTED, reveal=published)
    rows = (("Substitution", 307, 383, .04836, GOLD),
            ("Gibbs", 353, 458, .05454, MUTED),
            ("Importance sampling", 455, 308, .03286, MINT))
    for i, (name, y, dest, error, color) in enumerate(rows):
        _text(d, 64, y, name, 30, reveal=_beat(s, 2.95+i*.44, 3.6+i*.44))
        x0, x1 = 365, 625
        trace = _beat(s, 10.85+i*.36, 13.25+i*.36)
        if trace:
            path = []
            for j in range(61):
                u = trace*j/60
                path.append((x0+(x1-x0)*u, y+(dest-y)*u*u*(3-2*u)))
            d.line(path, fill=color, width=3)
            _dot(d, *path[-1], 4, color)
        shown = _beat(s, 12.5+i*.62, 14.7+i*.62)
        if shown:
            left, right = 647, 647+error*8260*shown
            _text(d, left, dest-16, name, 21, color, reveal=shown)
            d.rounded_rectangle((left, dest+4, right, dest+13), radius=4,
                                fill=_mix(BG, color, shown))
            _text(d, right+14, dest+7, f"{error:.3f}".lstrip("0"), 32, color,
                  serif=True, reveal=_beat(s, 14.15+i*.62, 14.85+i*.62))


_CASES = {
    22: (_growth, 17.820635, "Economics", "The Next Generation of the Penn World Table",
         "Feenstra, Inklaar & Timmer", 2015),
    18: (_selection, 16.237732, "Statistics", "Stability selection",
         "Meinshausen & Bühlmann", 2010),
    37: (_benchmark, 18.725578, "Statistical computing",
         "Sampling-Based Approaches to Calculating Marginal Densities", "Gelfand & Smith", 1990),
}


def render_case(finding_id: int, progress: float) -> Image.Image:
    """Return an independent RGB frame. Rows 621–719 are reserved for captions."""
    paint, duration, discipline, title, authors, year = _CASES[finding_id]
    seconds = max(0., min(duration, progress * (LEAD + duration + HOLD) - LEAD))
    frame = Image.new("RGB", (1280, 720), BG)
    d = ImageDraw.Draw(frame)
    _text(d, 62, 68, discipline, 67, serif=True)
    paint(d, seconds)
    d.line((64, 524, 1216, 524), fill=RULE)
    _text(d, 1216, 552, title, 31, serif=True, anchor="rm")
    _text(d, 1216, 586, f"{authors} · {year}", 23, MUTED, anchor="rm")
    return frame
