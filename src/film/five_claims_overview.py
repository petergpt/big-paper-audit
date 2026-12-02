"""The four opening scenes of Five Claims. Runtime dependencies: Pillow and NumPy.

Pass the same, read-only raw register to render_overview for all frames of a cut.
Layout, font and lettering caches are local to the renderer; no frame history is needed.
"""
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFont

W, H = 1280, 720
ASSETS = Path(__file__).with_name("film-assets")
BG, FG, MINT, RED, GOLD = "#151d27", "#f2ede1", "#99d2bf", "#f18691", "#d8b77f"
MUTED, RULE = "#a6b0b9", "#46505b"
OUTCOMES = ("consistent", "discrepancy", "mixed", "inconclusive")
OUTCOME_NAMES = ("Agreement within scope", "Discrepancy", "Mixed outcome", "Inconclusive")
OUTCOME_COLORS = (MINT, RED, GOLD, MUTED)
ISSUES = {
    "reporting": "Reporting and overstatement",
    "calculation": "Calculation and code",
    "statistics": "Study design and statistics",
    "data": "Data and samples",
    "proof": "Proof gaps and model limits",
    "measurement": "Measurement and classification",
    "reproduction": "Unexplained differences",
}
DISCLOSURE = ("unresolved", "reported_before", "no_prior_found")
DISC_NAMES = ("Unresolved", "Previously reported", "No prior report found")
FIELD_NAMES = {"Statistics and mathematical methods": "Statistics and methods",
               "Materials and engineering": "Materials & engineering",
               "Physics and astronomy": "Physics & astronomy",
               "Medicine and health": "Medicine & health"}
CASE_IDS = (22, 18, 54, 67, 500)


def _ease(t):
    t = np.clip(t, 0., 1.)
    return t * t * (3. - 2. * t)


def _phase(t, a, b):
    return _ease((t - a) / (b - a))


def _rgb(color):
    return np.asarray(ImageColor.getrgb(color), dtype=np.float32)


@lru_cache(maxsize=32)
def _font(size, serif):
    return ImageFont.truetype(str(ASSETS / ("serif.ttf" if serif else "dm.ttf")), size)


def _text(draw, x, y, message, size=21, color=FG, serif=False, anchor="lm"):
    draw.text((x, y), message, font=_font(size, serif), fill=color, anchor=anchor)


def _head(draw, title, subtitle=None):
    _text(draw, 64, 80, title, 64, serif=True)
    if subtitle:
        _text(draw, 67, 144, subtitle, 23, MUTED)


def _points(n):
    return np.empty((n, 2), dtype=np.float32)


def _color_rows(colors, indices):
    return np.asarray([_rgb(color) for color in colors])[indices]


def _hbar(points, idx, x, y, width, rows, height):
    """Column-major packing keeps even the unfinished end of a bar legible."""
    n = len(idx)
    if n:
        rank = np.arange(n)
        points[idx, 0] = x + (rank // rows + .5) * width / np.ceil(n / rows)
        points[idx, 1] = y + ((rank % rows + .5) / rows - .5) * height


def _travel(start, end, t, delay, bend):
    # Nearby marks depart a fraction of a beat apart, then land exactly on-grid.
    k = _ease((t - .17 * delay) / .83)
    pos = start + (end - start) * k[:, None]
    pos[:, 1] += 4 * k * (1 - k) * bend
    return pos, k


def _dots(frame, pos, colors, radius, opacity=1.):
    """Analytic one-pixel edge on subpixel centres; no per-mark PIL calls."""
    if not len(pos) or np.max(opacity) <= 0:
        return
    x, y = pos.T
    ix, iy = np.floor(pos).astype(np.int32).T
    dx, dy = x - ix, y - iy
    extent = int(np.ceil(np.max(radius) + .5))
    solid = np.broadcast_to(colors, (len(pos), 3))
    for j in range(1 - extent, extent + 1):
        for i in range(1 - extent, extent + 1):
            a = np.clip(radius + .5 - np.sqrt((dx-i)**2 + (dy-j)**2), 0, 1) * opacity
            px, py = ix+i, iy+j
            use = (a > 0) & (px >= 0) & (px < W) & (py >= 0) & (py < H)
            xx, yy = px[use], py[use]
            under = frame[yy, xx]
            frame[yy, xx] = under + (solid[use] - under) * a[use, None]


class _Cut:
    def __init__(self, data):
        self.data = data
        papers = data["papers"]
        claims = [c for c in data["claims"] if c["coverage"] in ("direct", "partial")]
        findings = sorted(data["findings"], key=lambda f: f["grade"])
        rng = np.random.default_rng(614)
        self.claim_delay = rng.random(len(claims)).astype("f")
        self.claim_bend = rng.uniform(-30, 30, len(claims)).astype("f")
        self.find_delay = rng.random(len(findings)).astype("f")
        self.find_bend = rng.uniform(-25, 25, len(findings)).astype("f")

        paper_index = {p["id"]: i for i, p in enumerate(papers)}
        cols = max(1, int(np.ceil(np.sqrt(len(papers) * 2.5))))
        rank = np.arange(len(papers))
        rows = int(np.ceil(len(papers) / cols))
        column = rank % cols
        px = 74 + column * 1096 / max(1, cols-1) + 8*(column//10)
        py = 191 + (rank // cols) * 425 / max(1, rows-1) + 11*(rank//cols >= 10)
        self.paper = np.column_stack((px, py))
        origin = [paper_index[c["paperId"]] for c in claims]
        self.origin = self.paper[origin] + rng.uniform((-4, -6), (4, 6), (len(claims), 2))
        self.claim_delay = .65 * self.origin[:, 0] / W + .35 * self.claim_delay
        self.outcome = np.array([OUTCOMES.index(c["outcome"]) for c in claims], dtype=int)
        self.ink = _color_rows(OUTCOME_COLORS, self.outcome)
        self.bars = _points(len(claims))
        self.outcome_counts = np.bincount(self.outcome, minlength=4)
        for i, n in enumerate(self.outcome_counts):
            idx = np.flatnonzero(self.outcome == i)
            idx = idx[np.argsort(self.origin[idx, 0], kind="stable")]
            _hbar(self.bars, idx, 346, 229+i*117,
                  852*n/max(1, max(self.outcome_counts)), 24, 62)

        field = np.array([papers[i]["field"] for i in origin])
        self.red = self.outcome == 1
        self.share = self.red.sum() / max(1, len(claims))
        self.fields = []
        for name in set(field):
            members = field == name
            hit = np.flatnonzero(members & self.red)
            self.fields.append((name, len(hit)/members.sum(), hit, members.sum()))
        self.fields.sort(key=lambda f: (-f[1], f[0]))
        self.rate_end = max(.05, np.ceil(max((f[1] for f in self.fields), default=0)*20)/20)
        self.field_pos = self.bars.copy()
        for i, (_, rate, hit, _) in enumerate(self.fields):
            _hbar(self.field_pos, hit, 331, self.field_y(i), rate/self.rate_end*682, 3, 13)

        self.grade = np.array([f["grade"] for f in findings], dtype=int)
        self.grade_counts = np.bincount(self.grade, minlength=11)
        self.grade_pos = _points(len(findings))
        self.grade_ink = _color_rows(("#b898a8", "#d69888", RED),
                                    (self.grade >= 5).astype(int) + (self.grade >= 8))
        self.scatter = _points(len(findings))
        cited = [papers[paper_index[f["paperId"]]].get("citations") for f in findings]
        citations = np.array([-1 if c is None else c for c in cited])
        self.highlight = (self.grade >= 8) & (citations >= 10000)
        self.cited_papers = len({f["paperId"] for f,h in zip(findings,self.highlight) if h})
        self.log_top = max(4.5, np.log10(max(1, citations.max(initial=0))) + .05)
        self.citation_ink = np.where(self.highlight[:, None], _rgb(RED), _rgb("#8f9aab"))
        for g in range(1, 11):
            idx = np.flatnonzero(self.grade == g)
            rank = np.arange(len(idx))
            self.grade_pos[idx, 0] = self.gx(g) + ((rank%22+.5)/22-.5)*68
            self.grade_pos[idx, 1] = 545 - (rank//22+.5)*310 / max(1,np.ceil(max(self.grade_counts)/22))
        self.scatter[:, 0] = np.array([self.gx(g) for g in self.grade]) + rng.uniform(-30,30,len(findings))
        self.scatter[:, 1] = np.where(citations < 0, 566, np.where(citations == 0, 542,
                                      self.cy(np.log10(np.maximum(1, citations)))))
        self.missing = np.count_nonzero(citations < 0)
        self.zero = np.count_nonzero(citations == 0)

        # A real one-to-many link supplies the bridge between the two units.
        links = {}
        for j, f in enumerate(findings):
            for cid in set(f["claimIds"]):
                links.setdefault((f["paperId"], cid), []).append(j)
        self.example = None
        self.children = []
        for i in np.flatnonzero(self.red):
            c = claims[i]
            indices = links.get((c["paperId"], c["id"]), [])
            if len(indices) in (2, 3) and len(set(self.grade[indices])) == len(indices):
                self.example, self.children = i, indices
                if len(indices) == 3:
                    break
        self.twig = np.column_stack((np.full(len(self.children), 747.),
                                     np.linspace(273, 470, len(self.children))))

        self.issue_pos = _points(len(findings))
        issue = np.array([f["issueType"] for f in findings])
        self.issues = sorted(((key,np.flatnonzero(issue == key)) for key in ISSUES),
                             key=lambda row: -len(row[1]))
        if sum(len(idx) for _, idx in self.issues) != len(findings):
            raise ValueError("Unrecognised issue type in register")
        for i, (_, idx) in enumerate(self.issues):
            _hbar(self.issue_pos, idx, 460, 216+i*67, 732*len(idx)/max(1,len(self.issues[0][1])), 12, 28)
        disc = np.array([DISCLOSURE.index(f["novelty"]) for f in findings], dtype=int)
        self.disc_counts = np.bincount(disc, minlength=3)
        self.disc_ink = _color_rows((MUTED, GOLD, MINT), disc)
        self.disc_pos = _points(len(findings))
        
        # Equal-area dots occupy nearly the same pitch in every disclosure group.
        for i, n in enumerate(self.disc_counts):
            y = 244 + i*156
            _hbar(self.disc_pos, np.flatnonzero(disc == i), 376, y,
                  824*n/max(1,max(self.disc_counts)), 18, 68)
        ids = {f["id"]: i for i,f in enumerate(findings)}
        self.cases = [ids[i] for i in CASE_IDS if i in ids]
        self.left = np.column_stack((np.full(len(self.cases), 66.),
                                     220 + np.arange(len(self.cases))*79.))
        self.back = np.empty((H,W,3), dtype=np.uint8)
        self.back[:] = _rgb(BG)
        self.layers = {}
        self.stills = {}

    @staticmethod
    def gx(g):
        return 162 + (g-1)*111

    def cy(self, magnitude):
        return 523 - magnitude*324/self.log_top

    def field_y(self,i):
        return 216 + i * min(49, 389/max(1,len(self.fields)-1))

    def layer(self, im, name, alpha, painter):
        if alpha <= 0:
            return
        if name not in self.layers:
            art = Image.new("RGBA", (W,H))
            painter(ImageDraw.Draw(art))
            box = art.getbbox()
            if box is None:
                return
            art = art.crop(box)
            self.layers[name] = (art.convert("RGB"), art.getchannel("A"), box[:2])
        ink, mask, xy = self.layers[name]
        if alpha < 1:
            mask = mask.point([int(i*alpha+.5) for i in range(256)])
        im.paste(ink, xy, mask)

    def paper_art(self,d):
        for x,y in self.paper:
            d.line([(x-5,y-7),(x+1,y-7),(x+5,y-3),(x+5,y+7),
                    (x-5,y+7),(x-5,y-7)],fill="#98a8af")
            d.line([(x+1,y-7),(x+1,y-3),(x+5,y-3)],fill="#98a8af")
            d.line((x-3,y,x+2,y),fill="#687985")
            d.line((x-3,y+3,x+1,y+3),fill="#687985")

    def outcome_type(self,d):
        _head(d, f"{len(self.bars):,} claims checked")
        for i,(name,n,color) in enumerate(zip(OUTCOME_NAMES,self.outcome_counts,OUTCOME_COLORS)):
            y = 229 + i*117
            _text(d,66,y-14,name,22)
            _text(d,66,y+20,f"{n:,}",32,color)

    def field_type(self,d):
        _head(d, f"{self.red.sum():,} claims showed a discrepancy",
              "Share of checked claims in each field")
        for i,(name,rate,hit,total) in enumerate(self.fields):
            y = self.field_y(i)
            _text(d,66,y,FIELD_NAMES.get(name,name),20)
            _text(d,344+rate/self.rate_end*682,y,f"{rate:.1%}",20,RED)
        x = 331 + self.share/self.rate_end*682
        for i in range(len(self.fields)):
            y = self.field_y(i)
            d.line((x,y-23,x,y-11),fill=RULE)
            d.line((x,y+11,x,y+23),fill=RULE)
        _text(d,x,654,f"All fields  {self.share:.1%}",20,FG,anchor="mm")

    def grade_type(self,d):
        _head(d,f"{len(self.grade):,} findings by severity")
        for g in range(1,11):
            n = self.grade_counts[g]
            _text(d,self.gx(g),526-np.ceil(n/22)*310/max(1,np.ceil(max(self.grade_counts)/22)),
                  f"{n:,}",20,FG,anchor="mm")
        d.line((106,548,1212,548),fill=RULE)

    def grade_axis(self,d):
        for g in range(1,11):
            _text(d,self.gx(g),604,str(g),19,FG,anchor="mm")
        for lo,hi,name,color in ((1,4,"Local","#b898a8"),(5,7,"Material","#d69888"),(8,10,"Critical",RED)):
            x, right = self.gx(lo)-50, self.gx(hi)+50
            d.line((x,627,right,627),fill=color)
            _text(d,(x+right)/2,651,name,20,color,anchor="mm")

    def cited_type(self,d):
        _head(d,"Critical findings in highly cited papers",
              f"{self.highlight.sum():,} critical findings in {self.cited_papers:,} papers with at least 10,000 citations")
        _text(d,66,180,"Paper citations",17,MUTED)
        for power in range(0,int(self.log_top)+1):
            y = self.cy(power)
            v = 10**power
            _text(d,101,y, f"{v//1000}k" if v>=1000 else str(v), 16,MUTED,anchor="rm")
            d.line((112,y,1212,y),fill=RULE if power == 4 else "#303a45")
        if self.zero:
            _text(d,101,542,"0",16,MUTED,anchor="rm")
        if self.missing:
            _text(d,101,566,"Unknown",16,MUTED,anchor="rm")
        d.line((112,579,1212,579),fill=RULE)
        x = self.gx(8)-50
        d.line([(x,197),(x,self.cy(4)),(1212,self.cy(4))],fill=RED,width=1)

    def issue_type(self,d):
        _head(d,"What went wrong?")
        for i,(key,idx) in enumerate(self.issues):
            y = 216+i*67
            _text(d,66,y,ISSUES[key],21)
            _text(d,441,y,f"{len(idx):,}",21,FG,anchor="rm")

    def disclosure_type(self,d):
        _head(d,"Had the finding been reported before?")
        for i, n in enumerate(self.disc_counts):
            x, y = 66, 244 + i*156
            color = (MUTED,GOLD,MINT)[i]
            _text(d,x,y-13,f"{n:,}",48,color,True)
            _text(d,x,y+32,DISC_NAMES[i],23)

    def frame(self, scene, t):
        frame = self.back.copy()
        layers = []
        def layer(name,a,painter):
            layers.append((name,a,painter))
        if scene == 0:
            move = _phase(t,.16,.76)
            pos,_ = _travel(self.origin,self.bars,move,self.claim_delay,self.claim_bend)
            _dots(frame,pos,self.ink,.81,_phase(t,.16,.38))
            layer("glyphs",1-_phase(t,.16,.41),self.paper_art)
            def opening(d):
                _text(d,66,60,"Big Paper Audit",24,MINT)
                _text(d,63,116,f"{len(self.paper):,} landmark papers",90,serif=True)
            layer("opening",1-_phase(t,.16,.34),opening)
            layer("outcome",_phase(t,.36,.70),self.outcome_type)
        elif scene == 1:
            m = _phase(t,.04,.68)
            fade = 1-_phase(t,.04,.37)
            pos,k = _travel(self.bars,self.field_pos,m,self.claim_delay,self.claim_bend)
            _dots(frame,pos,self.ink,.81+.78*k*self.red,np.where(self.red,1.,fade))
            layer("outcome",1-_phase(t,.04,.30),self.outcome_type)
            layer("field",_phase(t,.34,.66),self.field_type)
        elif scene == 2 and t < .48:
            idx = self.red
            _dots(frame,self.field_pos[idx],_rgb(RED),1.59,1-_phase(t,0,.18))
            layer("field",1-_phase(t,0,.14),self.field_type)
            m = _phase(t,.27,.48)
            start = self.grade_pos.copy()
            start[:,1] = 545
            pos,k = _travel(start,self.grade_pos,m,self.find_delay,self.find_bend*.18)
            visible = np.full(len(self.grade),_phase(t,.27,.46))
            radius = np.full(len(pos),1.34)
            if self.example is not None:
                root = np.array([492.,371.])
                orig = self.field_pos[self.example]
                p = _phase(t,.01,.13)
                root = orig + (root-orig)*p
                branch = _phase(t,.10,.22)
                tips = root + (self.twig-root)*branch
                a = _phase(t,0,.10)*(1-_phase(t,.26,.37))
                def split(d):
                    _head(d,"One claim can lead to several findings")
                    for tip,g in zip(tips,self.grade[self.children]):
                        d.line([tuple(root),tuple(tip)],fill=RULE,width=2)
                        if branch > .75:
                            color = tuple((_rgb(BG) + (_rgb(MUTED)-_rgb(BG))*_phase(branch,.75,1)).astype(int))
                            _text(d,tip[0]+18,tip[1],f"Grade {g}",22,color)
                    _text(d,root[0]-16,root[1],"One checked claim",25,FG,anchor="rm")
                    d.ellipse((root[0]-4,root[1]-4,root[0]+4,root[1]+4),fill=RED)
                for child,tip in zip(self.children,tips):
                    pos[child] = tip + (self.grade_pos[child]-tip)*k[child]
                    radius[child] += 2.3*(1-k[child])
                    visible[child] = _phase(t,.02,.12)
                # The split changes shape each frame; paint its moving strokes directly.
                if a > 0:
                    art = Image.fromarray(frame)
                    sheet = art.copy()
                    split(ImageDraw.Draw(sheet))
                    frame = np.array(Image.blend(art,sheet,float(a)))
            _dots(frame,pos,self.grade_ink,radius,visible)
            layer("grades",_phase(t,.30,.48),self.grade_type)
            layer("axis",_phase(t,.30,.48),self.grade_axis)
        elif scene == 2:
            m = _phase(t,.58,.87)
            pos,k = _travel(self.grade_pos,self.scatter,m,self.find_delay,self.find_bend*.4)
            color = self.grade_ink + (self.citation_ink-self.grade_ink)*k[:,None]
            radius = 1.34 + np.where(self.highlight,1.5,-.3)*k
            layer("grades",1-_phase(t,.58,.72),self.grade_type)
            layer("cites",_phase(t,.67,.87),self.cited_type)
            layer("axis",1,self.grade_axis)
            # Draw the axes below the swarm so the highlighted points remain clear.
            frame = self.underlay(frame,layers)
            _dots(frame,pos,color,radius)
        else:
            m = _phase(t,.01,.35)
            n = _phase(t,.49,.77)
            leave = _phase(t,.85,1)
            pos,k = _travel(self.scatter,self.issue_pos,m,self.find_delay,self.find_bend)
            ink = self.citation_ink + (_rgb("#d8a4a6")-self.citation_ink)*k[:,None]
            radius = 1.34+np.where(self.highlight,1.5,-.3)
            radius += (1.12-radius)*k
            if n > 0:
                pos,k = _travel(self.issue_pos,self.disc_pos,n,self.find_delay,self.find_bend)
                ink += (self.disc_ink-ink)*k[:,None]
                radius += (.99-radius)*k
            fade = 1-_phase(t,.86,.99)
            alpha = np.full(len(pos),fade)
            if leave > 0:
                ids = self.cases
                pos[ids] += (self.left-self.disc_pos[ids])*leave
                radius[ids] += 2.3*leave
                ink[ids] += (_rgb(MINT)-ink[ids])*leave
                alpha[ids] = 1
            layer("cites",1-_phase(t,.01,.19),self.cited_type)
            layer("axis",1-_phase(t,.01,.19),self.grade_axis)
            layer("issue",_phase(t,.16,.35)*(1-_phase(t,.49,.61)),self.issue_type)
            layer("disc",_phase(t,.59,.76)*fade,self.disclosure_type)
            frame = self.underlay(frame,layers)
            _dots(frame,pos,ink,radius,alpha)
        im = Image.fromarray(frame)
        for args in layers:
            self.layer(im,*args)
        return im

    def underlay(self,frame,layers):
        im = Image.fromarray(frame)
        for args in layers:
            self.layer(im,*args)
        layers.clear()
        return np.array(im)


_cut = None


def render_overview(scene_index, progress, data):
    """Return a deterministic 1280 × 720 RGB frame for overview scene 0–3."""
    global _cut
    if scene_index not in range(4) or not 0 <= progress <= 1:
        raise ValueError("Expected scene_index 0–3 and progress between 0 and 1")
    if _cut is None or _cut.data is not data:
        _cut = _Cut(data)
    # Share the exact boundary frame and cache settled compositions during holds.
    cut = _cut
    holds = (((0,.16),(.76,1)), ((0,.04),(.68,1)),
             ((.48,.58),(.87,1)), ((.35,.49),(.77,.85)))
    for a,b in holds[scene_index]:
        if a <= progress <= b:
            break
    else:
        return cut.frame(scene_index,progress)
    key = (scene_index,a)
    if scene_index == 1 and a == 0:
        key = (0,.76)
    if key not in cut.stills:
        cut.stills[key] = cut.frame(*key)
    return cut.stills[key].copy()
