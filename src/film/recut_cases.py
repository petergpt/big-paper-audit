"""Five editorial film scenes. All cues are in seconds from the first voice sample."""
from functools import lru_cache
from math import cos, log10, pi, radians, sin
from pathlib import Path

from PIL import Image, ImageChops, ImageColor, ImageDraw, ImageFilter, ImageOps

if __package__:
    from .film_style import face
else:
    from film_style import face


_SIZE = (1280, 720)
INK, PAPER = "#351E32", "#F3E7D5"
TEAL, COPPER = "#126859", "#984B2E"
_IVORY, _SEAFOAM = "#FFF5E2", "#A0E2CC"
_ART = Path(__file__).resolve().with_name("film-assets") / "v15"
_CREDITS = {
    500: ("Ecology", "The global biomass of wild mammals", "Greenspoon et al. · 2023"),
    22: ("Economics", "The Next Generation of the Penn World Table", "Feenstra, Inklaar & Timmer · 2015"),
    164: ("Social science", "How the Chinese Government\nFabricates Social Media Posts", "King, Pan & Roberts · 2017"),
    67: ("Materials science", "Computational Screening of All\nStoichiometric Inorganic Materials", "Davies et al. · 2016"),
    154: ("Astronomy", "Evidence for a large exomoon orbiting Kepler-1625b", "Teachey & Kipping · 2018"),
}


def _ease(t, start, end):
    p = max(0., min(1., (t-start)/(end-start)))
    return p*p*(3-2*p)


def _txt(d, x, baseline, text, size, role="body", fill=INK):
    d.text((x, baseline), text, font=face(size, role), fill=fill, anchor="ls")


@lru_cache(maxsize=2)
def _photograph(name):
    with Image.open(_ART / (name + ".jpg")) as src:
        return src.convert("RGB")


@lru_cache(maxsize=2)
def _scrim(name):
    # A horizontal graduated filter only under the lettering. The animals and
    # planetary limb on the right retain their source exposure.
    eco = name == "ecology"
    start, end = (210, 850) if eco else (210, 830)
    strip = Image.new("L", (1280, 1))
    strip.putdata([round((214 if eco else 87) * (1-_ease(x, start, end))) for x in range(1280)])
    return strip.resize(_SIZE)


def _photo_frame(name, width, left, top):
    """Sample a continuous 16:9 crop, in fractional source coordinates."""
    src = _photograph(name)
    w, h = src.size
    crop = (left*w, top*h, min(w, (left+width)*w), min(h, (top+width)*h))
    im = src.resize(_SIZE, Image.Resampling.BICUBIC, box=crop)
    im.paste("#211A23" if name == "ecology" else "#17131C", (0, 0, *_SIZE), _scrim(name))
    return im


def _ecology(t):
    # The opening crop ends at the waterline. Pull back from the same sheep
    # to include the whale in the very same exposure.
    pull = _ease(t, 5.38, 8.42)
    width = .395 + .605*pull
    im = _photo_frame("ecology", width, (1-width)*.973, 0.)
    d = ImageDraw.Draw(im)
    if t < 5.38:
        _txt(d, 61, 268, "Sheep or", 87, "display", _IVORY)
        _txt(d, 61, 353, "wild mammals?", 87, "display", _IVORY)
    elif t < 8.61:
        _txt(d, 64, 201, "Wild mammal biomass", 32, "label", _IVORY)
        _txt(d, 60, 313, "22.44", 96, "display", _IVORY)
        _txt(d, 65, 352, "Land", 26, "body", _IVORY)
        if t >= 6.24:
            _txt(d, 328, 310, "+ 39", 90, "display", _SEAFOAM)
            _txt(d, 386, 352, "Marine", 26, "body", _IVORY)
        _txt(d, 65, 403, "Million tonnes", 25, "body", _IVORY)
    else:
        _txt(d, 65, 208, "Land and marine mammals", 30, "label", _IVORY)
        _txt(d, 58, 337, "61.44", 145, "display", _IVORY)
        _txt(d, 65, 386, "million tonnes", 38, "body", _IVORY)
        if t >= 11.37:
            _txt(d, 65, 446, "Sheep", 29, "body", _IVORY)
            _txt(d, 163, 447, "38.9 million tonnes", 31, "label", _IVORY)
    return im


def _meter(d, p):
    # The engraved scale spans four decades. Tick positions and the index
    # both use log10(evidence ratio). No intermediate exact odds are asserted.
    cx, cy, radius = 301, 369, 184

    def point(decades, r):
        a = radians(-157 + 134*decades/4)
        return (cx+r*cos(a), cy+r*sin(a))

    d.line([point(i/100, radius) for i in range(401)], fill="#9D8F80", width=2)
    old, new = log10(7369), log10(27)
    current = old+(new-old)*p
    highlight = "#F2B28B" if p < .5 else _SEAFOAM
    for decade in range(4):
        for multiplier in range(1,10):
            value = decade+log10(multiplier)
            length = 18 if multiplier == 1 else 8 if multiplier == 5 else 4
            d.line([point(value, radius+4), point(value, radius+length+4)],
                   fill="#E7CCB1", width=2 if multiplier == 1 else 1)
    d.line([point(4, radius+4), point(4, radius+22)], fill="#E7CCB1", width=2)
    for decade, label in ((0, "1"), (4, "10⁴")):
        x, y = point(decade, radius+29)
        d.text((x, y+5), label, font=face(19, "body"), fill="#D6C6B5", anchor="mt")
    if p:
        d.line([point(old+(current-old)*i/90, radius) for i in range(91)], fill=highlight, width=4)
    d.polygon([point(current, radius+2), point(current-.068, radius-21),
               point(current+.068, radius-21)], fill=highlight)


def _astronomy(t):
    drift = _ease(t, 0, 9.68)
    width = 1-.043*drift
    im = _photo_frame("astronomy", width, .81*(1-width), .24*(1-width))
    d = ImageDraw.Draw(im)
    if t < 2.67:
        _txt(d, 61, 267, "A distant", 92, "display", _IVORY)
        _txt(d, 61, 355, "moon?", 92, "display", _IVORY)
        return im
    _txt(d, 63, 137, "Evidence for the moon model", 33, "body", _IVORY)
    p = _ease(t, 5.45, 8.68)
    _meter(d, p)
    # The physical index moves while the authors recalculate. Only the two
    # documented model comparisons receive numerical readouts.
    if p < 1:
        _txt(d, 68, 397, "7,369:1", 109, "display", _IVORY)
        _txt(d, 74, 443, "Initial comparison", 29, "label", "#F2B28B")
    else:
        _txt(d, 70, 397, "27:1", 124, "display", _IVORY)
        _txt(d, 74, 443, "Final calculation", 29, "label", _SEAFOAM)
    return im


@lru_cache(maxsize=1)
def _econ_plate():
    # The two physical survey pegs locate the dispatch on the commissioned plate.
    return _photograph('economics').resize((1280, 720), Image.Resampling.LANCZOS)


def _econ_path(fraction):
    # Follow the photographed copper filament from the far peg to the near peg.
    points = []
    steps = max(1, round(130*fraction))
    for i in range(steps+1):
        u = fraction*i/steps
        a = 1-u
        points.append((a**3*1193+3*a*a*u*1145+3*a*u*u*1049+u**3*986,
                       a**3*147+3*a*a*u*220+3*a*u*u*379+u**3*435))
    return points


def _economics(t):
    frame = _econ_plate().copy()
    d = ImageDraw.Draw(frame)
    travel = _ease(t, 6.15, 9.89)
    lift = _ease(t, 9.9, 11.56)
    path = _econ_path(travel)
    if travel:
        d.line(path, fill='#fff0c7', width=6, joint='curve')
        d.line(path, fill=COPPER, width=3, joint='curve')
    sx,sy = 1193,147
    # A surveyor's rotating sight follows the thread when the update is sent.
    x,y = path[-1]
    alpha = 1-_ease(t,9.89,10.34)
    if alpha>0:
        sight = Image.new('RGBA', (106,106))
        pen = ImageDraw.Draw(sight)
        bearing = -155+285*_ease(t,.22,5.94)+150*travel
        dark = (112,55,36,round(215*alpha))
        cream = (255,245,216,round(215*alpha))
        r = 23-7*travel
        for phase in (0,180):
            bounds = (53-r,53-r,53+r,53+r)
            pen.arc(bounds, bearing+phase-73, bearing+phase+42, fill=cream, width=4)
            pen.arc(bounds, bearing+phase-73, bearing+phase+42, fill=dark, width=2)
            a = (bearing+phase)*pi/180
            pen.line((53+(r-4)*cos(a),53+(r-4)*sin(a),53+(r+7)*cos(a),53+(r+7)*sin(a)),
                     fill=dark, width=2)
        if travel:
            pen.ellipse((50,50,56,56),fill='#fff5d3',outline=dark)
        frame.paste(sight, (round(x)-53,round(y)-53), sight)
    # Short leaders keep both labels outside the survey pegs and the wire.
    d.line([(sx-4,sy-14),(sx-22,sy-40),(sx-40,sy-40)], fill=INK,width=1)
    _txt(d, 950, 99, 'Price survey abroad', 24, 'label', INK)

    # This two-year paper trace lifts away from its old, level impression.
    # The only observations in it are the two years from the constructed test.
    x0,x1,y0 = 636,986,435
    h = 119*lift
    d.line((x0,y0+2,x1,y0+2), fill='#a78d75', width=3)
    edge = [(x0,y0), (x1,y0-h), (x1,y0-h+12), (x0,y0+4)]
    if h>0:
        shadow = Image.new('L',frame.size)
        ImageDraw.Draw(shadow).polygon([(x0,y0+5),(x1+7*lift,y0-h*.32),
                                        (x1+9*lift,y0-h*.32+14),(x0,y0+7)],fill=88)
        frame.paste('#4e4036', (0,0,1280,720), shadow.filter(ImageFilter.GaussianBlur(5)))
    d.polygon(edge, fill=TEAL if lift else COPPER)
    d.line([(x0,y0), (x1,y0-h)], fill=INK, width=2)
    d.line([(x0+2,y0+2), (x1,y0-h+2)], fill='#e8d8ab', width=2)
    for i in range(3,61):
        u=i/61
        x=x0+(x1-x0)*u
        y=y0-h*u
        d.line((x,y+4,x-2,y+4+6*u), fill='#bcbd99', width=1)
    d.ellipse((x0-5,y0-5,x0+5,y0+5), fill=INK, outline=PAPER, width=1)
    if lift:
        for i in range(8,int(h)-5,9):
            d.line((x1,y0-i,x1,y0-i-3),fill='#735647',width=2)
        d.ellipse((x1-5,y0-h-5,x1+5,y0-h+5), fill=TEAL, outline=PAPER,width=1)
    _txt(d, 653, 468, 'Domestic inputs fixed', 24, 'label', INK)

    # A slow close-in on the photographic relief keeps the mark and pegs together.
    push = _ease(t,0,11.56)
    frame = frame.transform((1280,720), Image.Transform.EXTENT,
                            (18*push,7*push,1280-4*push,720-5.375*push),
                            resample=Image.Resampling.BICUBIC)
    d = ImageDraw.Draw(frame)
    _txt(d, 64, 207, 'Growth in 2003–04', 37, 'body', INK)
    _txt(d, 64, 372, 'Three-country simulation', 23, 'label', INK)
    # Exchange complete readings, avoiding fictional interpolated percentages.
    first = 1-_ease(t,10.44,10.80)
    last = _ease(t,10.80,11.31)
    if first>0 or last>0:
        overlay = Image.new('RGBA', frame.size)
        pen = ImageDraw.Draw(overlay)
        value = '0%' if first>0 else '19.98%'
        alpha = first if first>0 else last
        color = ImageColor.getrgb(COPPER if first>0 else TEAL) + (round(255*alpha),)
        _txt(pen, 57, 327, value, 128, 'display', color)
        frame.paste(overlay, mask=overlay.getchannel('A'))
    return frame


@lru_cache(maxsize=12)
def _social_impression(palette, variant):
    """A relief-printed speech impression, with a curved lip and a folded tail."""
    colors = (
        ("#784737", "#52392F", "#FFD4AA", "#976851"),
        ("#765D49", "#463D35", "#FFDCBA", "#A17B5E"),
        ("#377B69", "#1C4A43", "#C5F2DC", "#5C9984"),
        ("#815C4D", "#624536", "#FFD6B0", "#AA8165"),
    )
    edge, front, glyph, stripe = colors[palette]
    tile = Image.new("RGBA", (422, 276))
    pen = ImageDraw.Draw(tile)
    # Evaluate the closed cubic silhouette before printing its side and face.
    curves = [
        ((16,107), (11,83), (20,66), (46,61)),
        ((46,61), (128,45), (267,24), (337,16)),
        ((337,16), (366,12), (388,19), (392,42)),
        ((392,42), (398,77), (398,116), (392,142)),
        ((392,142), (389,155), (377,164), (350,169)),
        ((350,169), (286,181), (183,195), (136,203)),
        ((136,203), (120,224), (83,248), (54,251)),
        ((54,251), (73,233), (79,220), (80,212)),
        ((80,212), (39,216), (27,207), (23,191)),
        ((23,191), (17,161), (17,129), (16,107)),
    ]
    outline = []
    for a,b,c,d in curves:
        for n in range(12):
            u = n/12
            outline.append(tuple((1-u)**3*a[j] + 3*u*(1-u)**2*b[j] +
                                 3*u*u*(1-u)*c[j] + u**3*d[j] for j in (0,1)))
    pen.polygon([(x+7,y+12) for x,y in outline], fill=edge)
    pen.polygon(outline, fill=front)
    pen.line(outline + [outline[0]], fill=glyph, width=4)
    # A pair of carved typographic quote marks; no invented post content.
    for x in (43, 79):
        y = 142-(x-43)*.15
        pts = [(x,y-5),(x+3,y-27),(x+13,y-43),(x+28,y-53),
               (x+32,y-47),(x+19,y-34),(x+15,y-24),(x+29,y-26),
               (x+28,y-6),(x+22,y),(x+6,y+3)]
        pen.polygon(pts, fill=glyph)
    line_counts = ((184,158,105), (151,201,139), (193,127,159))[variant]
    for j, span in enumerate(line_counts):
        x, y = 142, 96+22*j
        pen.line((x,y,x+span,y-.15*span), fill=glyph, width=5)
        pen.line((x,y+5,x+span,y+5-.15*span), fill=stripe, width=2)
    return tile



@lru_cache(maxsize=1)
def _social_street():
    original = _photograph("social")
    plate = original.resize(_SIZE, Image.Resampling.LANCZOS)
    # Graduated exposure protects the light citation on the wet pavement and
    # keeps the natural street image visible beneath the film's subtitles.
    density = Image.new("L",(160,90))
    density.putdata([round(100*_ease(y,52,89) + 36*_ease(y,47,67)*(1-_ease(x,80,106)))
                     for y in range(90) for x in range(160)])
    plate.paste((5,18,17), (0,0,1280,720),
                density.resize((1280,720), Image.Resampling.BILINEAR))
    return plate


def _social(t):
    street = _social_street()
    reach = _ease(t, .55, 4.55)
    consistent = _ease(t, 8.1, 13.0)
    # Start close to the hand and pull back into the street. Apply the same camera
    # transform to the photographic plate and the projected impressions.
    zoom = 1.033 - .033*reach
    cx, cy = 862, 275
    crop = (cx-cx/zoom, cy-cy/zoom, cx+(1280-cx)/zoom, cy+(720-cy)/zoom)
    im = street.resize((1280,720), Image.Resampling.BICUBIC, box=crop) if zoom > 1 else street.copy()
    # Coordinate the first hand-sized impression with the mobile's upper glass.
    # Its echoes extend to distant windows and contract as the scale changes.
    echoes = []
    for row in range(9):
        for lane in range(2 if row else 1):
            local = row == 0
            step = row/8
            phase = _ease(reach, .026+.050*row+.04*lane, .45+.055*row+.045*lane)
            if not local and phase <= 0:
                continue
            spread = (1 - .17*consistent)*phase
            x = 834 + (419*step+lane*(43-19*step))*spread
            y = 260 - (172*step**.72 + 43*sin(step*pi) - lane*(63-25*step))*spread
            # The close impression issues from the glass as the national field opens.
            x += 41*reach
            y -= 30*reach
            x = cx+(x-cx)*zoom
            y = cy+(y-cy)*zoom
            scale = (1 - .72*step)*(1 if local else phase)
            visibility = 1
            if row >= 7:
                visibility = 1 - _ease(consistent, .04, .97)
                scale *= .60+.40*visibility
            size = (158 if local else 128)*scale
            if size < 2 or visibility < .01:
                continue
            echoes.append((row, lane, x, y, size, visibility))
    art = Image.new("RGBA", im.size)
    for row,lane,x,y,size,visibility in reversed(echoes):
        palette = (1 if row == 0 else (0,3,1)[(row+lane)%3])
        motif = _social_impression(palette,(row+lane)%3)
        if consistent:
            motif = Image.blend(motif,_social_impression(2,(row+lane)%3),consistent)
        stamp = motif.resize((round(size),round(size*motif.height/motif.width)),
                             Image.Resampling.LANCZOS)
        opacity = (.94-.038*row)*visibility
        stamp.putalpha(stamp.getchannel("A").point(lambda a:round(a*opacity)))
        art.alpha_composite(stamp,(round(x-size/2),round(y-stamp.height/2)))
    im.paste(art,(0,0),art)
    draw = ImageDraw.Draw(im)
    pale, mint = "#FCF5E8", "#B8ECDA"
    if t < 3.92:
        _txt(draw,62,208,"Local posts",34,"body",pale)
        _txt(draw,55,327,"Jiangxi",128,"display",pale)
        _txt(draw,62,394,"province, China",35,"body",pale)
    else:
        alternative = t >= 12.58
        _txt(draw,62,197,"National projection",33,"body",pale)
        value = "328" if alternative else "448"
        ink = mint if alternative else pale
        _txt(draw,53,327,value,148,"display",ink)
        advance = face(148,"display").getlength(value)
        _txt(draw,65+advance,326,"million",45,"body",ink)
        _txt(draw,62,382,"fabricated posts per year",30,"body",pale)
        if alternative:
            _txt(draw,62,435,"With one provincial user count",24,"label",mint)
    return im


@lru_cache(maxsize=1)
def _crystal_plate():
    photo = _photograph("materials").resize((1280, 720), Image.Resampling.LANCZOS)
    # Lift the foreground intergrowth directly from the macro plate. Its two
    # interlocking facets, inclusions and chips remain identical in each visit.
    outline = [(1014,72),(1051,88),(1077,101),(1087,100),(1105,118),
               (1135,142),(1143,153),(1149,178),(1140,217),(1135,253),
               (1125,281),(1114,304),(1098,320),(1114,332),(1118,350),
               (1111,389),(1106,426),(1109,456),(1102,480),(1088,494),
               (1072,492),(1032,517),(1006,539),(976,551),(945,548),
               (911,548),(891,542),(864,547),(855,536),(854,518),
               (846,499),(850,477),(849,462),(858,444),(862,424),
               (870,401),(876,383),(893,365),(921,345),(947,325),
               (950,306),(932,296),(914,283),(903,269),(895,254),
               (884,240),(882,216),(886,189),(901,173),(932,142),
               (956,121),(984,91)]
    mask = Image.new("L", photo.size)
    ImageDraw.Draw(mask).polygon(outline, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(.7))
    box = mask.getbbox()
    exhibit = photo.crop(box).convert("RGBA")
    exhibit.putalpha(mask.crop(box))

    # Continue the actual stone substrate into the space vacated by the group.
    # Feathered lighting over the left side keeps the archival titling legible.
    stone = photo.crop((0, 0, 427, 720))
    surface = Image.new("RGB", photo.size)
    for i in range(3):
        surface.paste(stone if i%2 == 0 else ImageOps.mirror(stone), (427*i, 0))
    surface = Image.blend(surface, Image.new("RGB", photo.size, "#EEE4D3"), .32)
    scrim = Image.new("L", (1280, 1))
    scrim.putdata([round(120*(1-_ease(x, 100, 700))) for x in range(1280)])
    scrim = scrim.resize(photo.size)
    for background in (photo, surface):
        background.paste("#F8EEDD", (0, 0, *photo.size), scrim)
    return photo, surface, exhibit, box


def _materials(t):
    photo, surface, exhibit, box = _crystal_plate()
    isolation = _ease(t, 3.95, 5.45)
    spread = _ease(t, 5.05, 6.66) * (1-_ease(t, 7.44, 9.55))
    im = Image.blend(photo, surface, isolation)
    if t < 3.95:
        # Slowly ease out of the macro establishing shot, arriving precisely
        # at the crop from which the translucent specimen is lifted.
        drift = 1-_ease(t, 0, 3.95)
        im = im.resize(im.size, Image.Resampling.BICUBIC,
                       box=(23*drift, 9*drift, 1280-3*drift, 720-5.625*drift))
    if isolation:
        # All three are exposures of the same physical detail. They begin
        # and end in register, borrowing the camera angle from the photograph.
        zoom = 1-.37*spread
        size = tuple(round(n*zoom) for n in exhibit.size)
        specimen = exhibit.resize(size, Image.Resampling.LANCZOS)
        cx = .5*(box[0]+box[2]) - 25*_ease(t, 5.45, 6.66)
        cy = .5*(box[1]+box[3]) + 14*_ease(t, 5.45, 6.66)
        width, height = specimen.size
        centers = [(cx, cy)] if spread < .001 else [
            (cx+dx*spread, cy+dy*spread)
            for dx, dy in ((180, -108), (-32, -57), (-248, -1))]
        # Contact and refracted shadow travel with each specimen. Take their
        # union so overlapping exposures cast exactly one shadow in register.
        shade = Image.new("L", im.size)
        for x, y in centers:
            shadow = Image.new("L", (width+70, 108))
            pen = ImageDraw.Draw(shadow)
            pen.ellipse((24,35,width+18,75), fill=round(78*isolation))
            pen.ellipse((width*.23+22,42,width*.78+22,63), fill=round(115*isolation))
            shadow = shadow.filter(ImageFilter.GaussianBlur(10))
            pt = (round(x-width*.55-34), round(y+height*.50-51))
            area = (*pt, pt[0]+shadow.width, pt[1]+shadow.height)
            shade.paste(ImageChops.lighter(shade.crop(area), shadow), pt)
        im.paste("#70551F", (0, 0, *im.size), shade)
        for x, y in centers:
            im.paste(specimen, (round(x-width*.5), round(y-height*.5)), specimen)
    d = ImageDraw.Draw(im)
    _txt(d, 62, 188, "Four-ion combinations", 32, "label", INK)
    first = _ease(t, 2.50, 2.82) * (1-_ease(t, 8.88, 9.29))
    last = _ease(t, 9.29, 9.83)
    if first or last:
        layer = Image.new("RGBA", im.size)
        pen = ImageDraw.Draw(layer)
        n, detail, color, opacity = (
            ("32.38", "Search entries", COPPER, first) if first else
            ("5.66", "Each ion combination and ratio once", TEAL, last))
        _txt(pen, 55, 329, n, 141, "display", color)
        _txt(pen, 63, 383, "billion", 49, "body", color)
        _txt(pen, 63, 432, detail, 25, "body", INK)
        alpha = layer.getchannel("A")
        if opacity < 1:
            alpha = alpha.point(lambda value: round(opacity*value))
        im.paste(layer, (0, 0), alpha)
    return im


_RENDER = {500: _ecology, 22: _economics, 164: _social, 67: _materials, 154: _astronomy}


def render_case(finding_id: int, elapsed: float, duration: float) -> Image.Image:
    """Draw an independent full-bleed RGB frame at an elapsed voice time."""
    if duration <= 0:
        raise ValueError("duration must be positive")
    if finding_id not in _RENDER:
        raise ValueError(f"Unknown case {finding_id}")
    im = _RENDER[finding_id](min(duration, max(0., elapsed)))
    field, paper, byline = _CREDITS[finding_id]
    dark = finding_id in (500, 164, 154)
    d = ImageDraw.Draw(im)
    _txt(d, 62, 66, field, 36, "label", _IVORY if dark else INK)
    for i, line in enumerate(reversed(paper.splitlines())):
        _txt(d, 62, 526-29*i, line, 25, "label", _IVORY if dark else INK)
    _txt(d, 62, 561, byline, 24, "body", _IVORY if dark else INK)
    return im
