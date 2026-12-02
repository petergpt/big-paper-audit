"""Pillow case shots for the recut. Times are seconds within a single shot."""
from functools import lru_cache
from math import cos, log10, pi, sin

from PIL import Image, ImageColor, ImageDraw

if __package__:
    from .film_style import BG, FG, GOLD, MINT, MUTED, RULE, _font
else:
    from film_style import BG, FG, GOLD, MINT, MUTED, RULE, _font


# The last 116 rows are reserved for subtitles.
_SIZE = (1280, 720)
_CREDITS = {
    22: ("Economics", "The Next Generation of the Penn World Table", "Feenstra, Inklaar & Timmer", 2015),
    164: ("Social science", "How the Chinese Government Fabricates Social Media Posts", "King, Pan & Roberts", 2017),
    154: ("Astronomy", "Evidence for a large exomoon orbiting Kepler-1625b", "Teachey & Kipping", 2018),
    500: ("Ecology", "The global biomass of wild mammals", "Greenspoon et al.", 2023),
    67: ("Materials science", "Computational Screening of All Stoichiometric Inorganic Materials",
         "Davies et al.", 2016),
}


def _type(d, x, y, text, size, color=FG, *, serif=False, anchor="lm"):
    d.text((x, y), text, font=_font(size, serif), fill=color, anchor=anchor)


def _mix(a, b, t):
    return tuple(round(x + t * (y - x)) for x, y in zip(ImageColor.getrgb(a), ImageColor.getrgb(b)))


def _reveal(d, p, x, y, text, size, color, **style):
    """Fade the result in during the latter half of the chart's move."""
    t = max(0., min(1., 2*p-1))
    if t:
        _type(d, x, y, text, size, _mix(BG, color, t*t*(3-2*t)), **style)


def _disc(d, x, y, r, ink):
    d.ellipse((x-r, y-r, x+r, y+r), fill=ink)


def _heading(d, line):
    _type(d, 72, 135, line, 49, serif=True)


def _econ_plate(im, d):
    _heading(d, "Earlier growth in a three-country test")
    _type(d, 164, 481, "Original price survey", 24, anchor="mm")
    _type(d, 884, 481, "New survey abroad", 24, anchor="mm")
    _type(d, 188, 365, "0%", 57, GOLD, serif=True)
    d.line((172, 413, 884, 413), fill=RULE, width=1)
    for y in range(301, 410, 10):
        d.line((884, y, 884, y+3), fill=RULE)


def _econ(im, p):
    # One pivot between two measurement regimes, with no intermediate data labels.
    plot = Image.new("RGBA", (1470, 310))
    d = ImageDraw.Draw(plot)
    y = (413 - 132*p - 269)*2
    d.line((24, 288, 1464, y), fill=MINT, width=6)
    _disc(d, 1464, y, 6, MINT)
    _disc(d, 24, 288, 9, GOLD)
    plot = plot.resize((735, 155), Image.Resampling.LANCZOS)
    im.paste(plot, (152, 269), plot)
    _reveal(ImageDraw.Draw(im), p, 908, 255, "19.98%", 57, MINT, serif=True)


def _post(d, i, color):
    col, row = divmod(i, 2)
    x, y = 76 + 40*col, 334 + 42*row
    d.rounded_rectangle((x, y, x+26, y+20), radius=4, fill=color)
    d.polygon([(x+5,y+18), (x+5,y+25), (x+13,y+18)], fill=color)
    d.line((x+5,y+7,x+21,y+7), fill=BG, width=2)
    d.line((x+5,y+12,x+16,y+12), fill=BG, width=2)


def _social_plate(im, d):
    _heading(d, "Projected annual fabricated posts")
    _type(d, 74, 241, "448 million", 58, GOLD, serif=True)
    _type(d, 74, 292, "Published estimate", 24)
    for i in range(56):
        _post(d, i, MINT if i < 41 else GOLD)


def _social(im, p):
    d = ImageDraw.Draw(im)
    _reveal(d, p, 658, 241, "328 million", 58, MINT, serif=True)
    _reveal(d, p, 658, 292, "Consistent user count", 24, FG)
    for i in range(41, 56):
        strength = min(1., max(0., 56 - 15*p - i))
        if strength < 1.:
            _post(d, i, _mix(BG, GOLD, strength))


def _contour(start, segments):
    """Sample a small hand-drawn cubic silhouette."""
    pts = [start]
    for a, b, end in segments:
        x, y = pts[-1]
        for k in range(1, 15):
            t = k/14
            u = 1-t
            pts.append((u**3*x + 3*u*u*t*a[0] + 3*u*t*t*b[0] + t**3*end[0],
                        u**3*y + 3*u*u*t*a[1] + 3*u*t*t*b[1] + t**3*end[1]))
    return pts


def _animal(im, kind, x, y, color):
    # Small natural-history silhouettes in the margins of the two measurements.
    if kind == "sheep":
        path = _contour((9, 39), [
            ((4, 33), (5, 23), (12, 19)), ((12, 11), (20, 7), (28, 8)),
            ((31, 1), (42, 3), (47, 6)), ((54, 1), (67, 2), (71, 9)),
            ((78, 6), (82, 10), (86, 14)), ((90, 12), (93, 14), (97, 17)),
            ((102, 18), (107, 26), (110, 31)), ((107, 36), (100, 36), (96, 32)),
            ((93, 34), (91, 37), (88, 36)), ((88, 43), (84, 46), (78, 47)),
            ((75, 54), (77, 61), (76, 66)), ((76, 67), (71, 67), (70, 66)),
            ((69, 59), (68, 53), (66, 50)), ((55, 54), (42, 53), (36, 50)),
            ((32, 55), (32, 61), (31, 65)), ((30, 67), (25, 66), (24, 65)),
            ((25, 58), (24, 51), (23, 47)), ((16, 46), (13, 44), (11, 40)),
            ((9, 45), (4, 45), (3, 43)), ((6, 40), (7, 37), (9, 39))])
    else:
        path = _contour((4, 34), [
            ((18, 17), (45, 17), (64, 20)), ((74, 22), (87, 22), (98, 17)),
            ((96, 10), (95, 7), (97, 3)), ((103, 6), (107, 11), (107, 16)),
            ((114, 12), (120, 12), (127, 14)), ((122, 21), (116, 24), (106, 24)),
            ((89, 38), (75, 44), (60, 46)), ((61, 52), (66, 57), (72, 60)),
            ((61, 62), (49, 55), (44, 48)), ((27, 48), (10, 44), (4, 38)),
            ((2, 37), (2, 36), (4, 34))])
    stamp = Image.new("RGBA", (260, 142))
    ImageDraw.Draw(stamp).polygon([(2*a, 2*b) for a,b in path], fill=color)
    stamp = stamp.resize((130, 71), Image.Resampling.LANCZOS)
    im.paste(stamp, (x,y), stamp)


def _ecology_plate(im, d):
    _heading(d, "Do sheep outweigh all wild mammals?")
    _type(d, 74, 198, "Million tonnes", 24, MUTED)
    _animal(im, "sheep", 78, 255, GOLD)
    _animal(im, "whale", 73, 379, MINT)
    x, scale = 244, 13.1
    _type(d, x, 259, "Sheep", 25)
    _type(d, x, 383, "All wild mammals", 25)
    _type(d, x+38.9*scale+18, 300, "38.9", 40, GOLD, serif=True)
    d.rectangle((x,290,x+38.9*scale,306), fill=GOLD)
    d.rectangle((x,414,x+61.44*scale,430), outline=RULE)
    d.rectangle((x,414,x+22.44*scale,430), fill=MINT)
    _type(d, x, 464, "Land", 22, MINT)
    _type(d, x+22.44*scale+14, 464, "Marine", 22, FG)


def _ecology(im, p):
    x = 244 + 22.44*13.1
    _reveal(ImageDraw.Draw(im), p, 244+61.44*13.1+18, 424, "61.44", 40, MINT, serif=True)
    if p > 0:
        ImageDraw.Draw(im).rectangle((x,414,x + 39*13.1*p,430), fill=FG)


@lru_cache(maxsize=1)
def _ion_stamp():
    # Abstract signature, repeated identically. Node spacing encodes no bond length.
    stamp = Image.new("RGBA", (390, 318))
    d = ImageDraw.Draw(stamp)
    nodes = [(32, 100, 12), (72, 34, 18), (159, 55, 13), (123, 124, 17)]
    points = [(2*x, 2*y) for x, y, r in nodes]
    d.line(points + [points[0]], fill=MINT, width=4)
    d.line([points[1], points[3]], fill=MINT, width=3)
    for x,y,r in nodes:
        _disc(d, 2*x, 2*y, 2*r, MINT)
        _disc(d, 2*x, 2*y, 2*r-4, BG)
        _disc(d, 2*x, 2*y, 5, MINT)
    return stamp.resize((195,159), Image.Resampling.LANCZOS)


def _materials_plate(im, d):
    _heading(d, "Four-ion combinations")
    _type(d, 753, 284, "32.38 billion", 61, GOLD, serif=True)
    _type(d, 757, 335, "Including repeats", 24)


def _materials(im, p):
    d = ImageDraw.Draw(im)
    _reveal(d, p, 753, 411, "5.66 billion", 61, MINT, serif=True)
    _reveal(d, p, 757, 462, "Counted once", 24, FG)
    stamp = _ion_stamp()
    for dx in (-203, 0, 203):
        x = round(280+(1-p)*dx)
        im.paste(stamp, (x, 279), stamp)


def _planet(im):
    # Stylized Kepler-1625b and candidate moon, with bands clipped to the disk.
    art = Image.new("RGBA", (730, 510))
    d = ImageDraw.Draw(art)
    cx, cy = 355, 256
    ring = []
    for n in range(181):
        t = 2*pi*n/180
        dx, dy = 335*cos(t), 91*sin(t)
        ring.append((cx+.96*dx+.28*dy, cy-.28*dx+.96*dy))
    d.line(ring, fill=RULE, width=3)
    box = (cx-147,cy-147,cx+147,cy+147)
    bands = Image.new("RGBA", art.size)
    bd = ImageDraw.Draw(bands)
    bd.ellipse(box, fill=_mix(BG, MINT, .16))
    for dy in (-124, -89, -80, -35, -27, -18, 21, 69, 77, 125):
        bd.arc((cx-263,cy+dy-226,cx+240,cy+dy+34), 0, 180,
               fill=_mix(BG, MINT, .53), width=3 if dy in (-35,69) else 2)
    mask = Image.new("L", art.size)
    ImageDraw.Draw(mask).ellipse(box, fill=255)
    art.paste(bands, (0,0), mask)
    d.ellipse(box, outline=MINT, width=3)
    d.line(ring[:91], fill=_mix(RULE, MINT, .50), width=3)
    mx, my = ring[10]
    _disc(d, mx, my, 22, GOLD)
    _disc(d, mx+7, my-6, 4, _mix(BG, GOLD, .65))
    _disc(d, mx-6, my+7, 3, _mix(BG, GOLD, .65))
    art = art.resize((365,255), Image.Resampling.LANCZOS)
    im.paste(art, (63, 222), art)


def _ratio_x(ratio):
    return 489 + 162*log10(ratio)


def _astro_plate(im, d):
    _heading(d, "Evidence for a distant moon")
    _planet(im)
    x = _ratio_x(7369)
    _type(d, x, 270, "Published", 23, anchor="mm")
    _type(d, x, 315, "7,369:1", 54, GOLD, serif=True, anchor="mm")
    d.line((x, 350, x, 368), fill=GOLD, width=2)
    d.line((_ratio_x(1),379,_ratio_x(10000),379), fill=RULE, width=2)
    for i in range(5):
        x = _ratio_x(10**i)
        d.line((x,378,x,389), fill=RULE, width=2)
    _type(d, _ratio_x(1), 410, "1:1", 18, MUTED, anchor="mm")


def _astro(im, p):
    d = ImageDraw.Draw(im)
    x0, x1 = _ratio_x(7369), _ratio_x(27)
    _reveal(d, p, x1, 270, "Final run", 23, FG, anchor="mm")
    _reveal(d, p, x1, 315, "27:1", 54, MINT, serif=True, anchor="mm")
    x = x0 + p*(x1-x0)
    d.line((x,379,x0,379), fill=MINT, width=4)
    _disc(d, x0, 379, 5, GOLD)
    _disc(d, x, 379, 8, _mix(GOLD, MINT, min(1., 4*p)))


_PLATES = {22: _econ_plate, 164: _social_plate, 154: _astro_plate, 500: _ecology_plate, 67: _materials_plate}
_MOTION = {22: _econ, 164: _social, 154: _astro, 500: _ecology, 67: _materials}


@lru_cache(maxsize=8)
def _plate(finding_id):
    im = Image.new("RGB", _SIZE, BG)
    d = ImageDraw.Draw(im)
    field, title, author, year = _CREDITS[finding_id]
    _type(d, 72, 61, field, 31, MINT)
    _PLATES[finding_id](im, d)
    _type(d, 1207, 540, title, 26, serif=True, anchor="rm")
    _type(d, 1207, 576, f"{year}  ·  {author}", 21, MUTED, anchor="rm")
    return im


def render_case(finding_id: int, elapsed: float, duration: float) -> Image.Image:
    """Return an independent 1280×720 RGB frame. Hold both ends of the single move."""
    if duration <= 0:
        raise ValueError("duration must be positive")
    if finding_id not in _CREDITS:
        raise ValueError(f"Unknown case {finding_id}")
    t = min(1., max(0., (elapsed/duration-.19)/.59))
    progress = t*t*(3-2*t)
    im = _plate(finding_id).copy()
    _MOTION[finding_id](im, progress)
    return im
