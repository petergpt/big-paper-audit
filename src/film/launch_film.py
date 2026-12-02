"""Build the public launch cut from the public register and the timed Alba narration."""
import argparse
from collections import Counter
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
import wave

from PIL import Image, ImageDraw
from film_style import BG, FG, GOLD, MINT, MUTED, RULE, CAPTION_BG, CAPTION_FG, face
from recut_cases import render_case

FPS = 24
CASE_IDS = (500, 22, 164, 67, 154)
SCENES = ("The audit", "Ecology", "Economics", "Social science", "Materials science", "Astronomy", "Explore the audit")
REPO = "github.com/petergpt/big-paper-audit"
VOICE = "en_GB-alba-medium"


def stamp(seconds):
    ms = round(1000 * seconds)
    return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02}.{ms%1000:03}"


def smooth(x):
    x = min(1, max(0, x))
    return x*x*(3-2*x)


def write(draw, xy, text, size, role="body", color=FG, anchor="lt"):
    draw.text(xy, text, font=face(size, role), fill=color, anchor=anchor)


class PaperGrid:
    """The same paper occupies the same square throughout the opening."""

    def __init__(self, data):
        central = {(c["paperId"], c["id"]) for c in data["claims"] if c["role"] == "central"}
        self.affected = {f["paperId"] for f in data["findings"]
                         if f["scopeType"] == "publication" and f["grade"] >= 5
                         and f["impact"] in ("weakened", "overturned")
                         and any((f["paperId"], cid) in central for cid in f["claimIds"])}
        self.failures = Counter(c["paperId"] for c in data["claims"] if c["outcome"] == "discrepancy")
        self.ids = [p["id"] for p in data["papers"]]
        self.checked = sum(c["coverage"] in ("direct", "partial") for c in data["claims"])
        assert (len(self.ids), len(self.affected), self.failures.total(), len(self.failures)) == (1000, 97, 1531, 681)
        assert self.checked == 14408 and max(self.failures.values()) <= 9
        assert round(self.checked / len(self.ids)) == 14

    @lru_cache(maxsize=4)
    def matrix(self, stage):
        # Ten groups of one hundred. The gap every ten rows/columns is intentional.
        im = Image.new("RGB", (615, 344), BG)
        d = ImageDraw.Draw(im)
        for i, pid in enumerate(self.ids):
            block, cell = divmod(i, 100)
            by, bx = divmod(block, 5)
            cy, cx = divmod(cell, 10)
            x, y = 125*bx + 11*cx, 181*by + 15*cy
            if stage == 0:
                d.rectangle((x, y, x+7, y+9), fill=MINT)
            elif stage == 1:
                ink = GOLD if pid in self.affected else "#D7DAD0"
                d.rectangle((x, y, x+7, y+9), fill=ink)
            elif self.failures[pid]:
                d.rectangle((x, y, x+7, y+9), fill=("#F0D4C6" if stage == 2 else "#DFA68E"))
                # Each small horizontal mark is one claim. Up to nine marks fit.
                for k in range(self.failures[pid]):
                    ry, rx = divmod(k, 3)
                    left, top = x+rx*3, y+ry*3
                    d.rectangle((left, top, left+1, top+1), fill=GOLD)
            else:
                d.rectangle((x, y, x+7, y+9), fill="#E3E5DC")
        return im

    @lru_cache(maxsize=4)
    def copy_block(self, stage):
        block = Image.new("RGB", (555, 394), BG)
        d = ImageDraw.Draw(block)
        if stage == 0:
            number, color = f"{len(self.ids):,}", FG
            lines = ("papers audited",)
        elif stage == 1:
            number, color = str(len(self.affected)), GOLD
            lines = ("papers where errors", "weakened or overturned", "a main claim")
        else:
            number, color = f"{self.failures.total():,}", GOLD
            lines = ("claims failed a check",)
        write(d, (0, 17), number, 143, "number", color)
        for i, line in enumerate(lines):
            write(d, (5, 166 + i*40), line, 32, "body")
        if stage == 3:
            write(d, (5, 214), f"across {len(self.failures)} papers", 34, "label", MINT)
        return block

    @lru_cache(maxsize=1)
    def background(self):
        im = Image.new("RGB", (1280, 720), BG)
        d = ImageDraw.Draw(im)
        write(d, (60, 46), "Big Paper Audit", 108, "title")
        d.line((64, 164, 1216, 164), fill=RULE, width=2)
        return im

    def frame(self, seconds, sentences, claim_cue):
        starts = (0., sentences[1]["start_seconds"], claim_cue, sentences[3]["start_seconds"])
        stage = max([0] + [i for i, start in enumerate(starts) if seconds >= start])
        t = smooth((seconds - starts[stage]) / .64)
        im = self.background().copy()
        copy = self.copy_block(stage)
        matrix = self.matrix(stage)
        if stage and t < 1:
            copy = Image.blend(self.copy_block(stage-1), copy, t)
            old = self.matrix(stage-1).copy()
            # Each bundle changes in sequence while the reader keeps their place.
            for col in range(5):
                box = (125*col, 0, min(125*col+118, old.width), old.height)
                amount = smooth((t-.10*col)/.60)
                old.paste(Image.blend(old.crop(box), matrix.crop(box), amount), box[:2])
            matrix = old
        im.paste(copy, (60, 203))
        im.paste(matrix, (606, 223))
        return im


def outro():
    im = Image.new("RGB", (1280, 720), BG)
    d = ImageDraw.Draw(im)
    # Three paper outlines echo the opening field of one thousand small sheets.
    for i, shade in enumerate(("#B7CEC2", "#91B5A4", MINT)):
        x, y = 979-i*20, 116+i*21
        d.polygon(((x,y),(x+125,y),(x+177,y+52),(x+177,y+254),(x,y+254)),
                  fill=BG, outline=shade, width=3)
        d.line((x+125,y,x+125,y+52,x+177,y+52), fill=shade, width=3)
        if i == 2:
            for j, width in enumerate((111, 92, 108, 65)):
                d.rectangle((x+27,y+95+26*j,x+27+width,y+99+26*j),fill=shade)
    write(d, (64, 176), "Big Paper Audit", 96, "title")
    write(d, (69, 332), REPO, 43, "label", MINT)
    return im


CAPTION_SIZE = 46
CAPTION_WIDTH = 1136
CAPTION_TOP = 594


def caption_lines(text):
    font = face(CAPTION_SIZE, "caption")
    if "\n" in text:
        lines = text.splitlines()
        if len(lines) == 2 and all(font.getlength(line) <= CAPTION_WIDTH for line in lines):
            return text
        raise ValueError(f"Edited subtitle does not fit: {text}")
    if font.getlength(text) <= CAPTION_WIDTH:
        return text
    words = text.split()
    choices = []
    for i in range(1, len(words)):
        first, second = " ".join(words[:i]), " ".join(words[i:])
        widths = (font.getlength(first), font.getlength(second))
        if max(widths) <= CAPTION_WIDTH:
            # Prefer a clause break and keep short grammatical pairs together.
            penalty = 100 if words[i-1].lower() in ("a","an","the","to","and","of","in") else 0
            bonus = 110 if first.endswith((",", ".", "?")) else 0
            choices.append((abs(widths[0]-widths[1]) + penalty - bonus, first, second))
    if not choices:
        raise ValueError(f"Caption is too long for two lines: {text}")
    _, first, second = min(choices)
    return first + "\n" + second


@lru_cache(maxsize=96)
def caption_band(message):
    band = Image.new("RGB", (1280, 720-CAPTION_TOP), CAPTION_BG)
    if message:
        d = ImageDraw.Draw(band)
        lines = message.splitlines()
        for i, line in enumerate(lines):
            baseline = 62 + (i-(len(lines)-1)/2)*49
            write(d, (640, baseline), line, CAPTION_SIZE, "caption", CAPTION_FG, "mm")
    return band


def build(args):
    register = json.loads(args.register.read_bytes())
    grid = PaperGrid(register)
    for fid in CASE_IDS:
        f = next(x for x in register['findings'] if x['id']==fid)
        assert f['scopeType'] == 'publication' and f['grade'] >= 5 and f['novelty'] == 'no_prior_found'
        assert any(c['id'] in f['claimIds'] and c['outcome'] == 'discrepancy'
                   for c in register['claims'] if c['paperId'] == f['paperId'])
    timing = json.loads((args.voice/'timings.json').read_bytes())
    script = (args.voice/'script.json').read_bytes()
    assert timing['voice_id']==VOICE and hashlib.sha256(script).hexdigest()==timing['script_sha256']
    rows = timing['scenes']
    assert len(rows) == len(SCENES) and len(rows[0]['sentence_cues']) == 4
    sr = timing['sample_rate_hz']
    caption_rows = json.loads((args.voice/'caption-cues.json').read_bytes())['scenes']
    sync = json.loads((args.voice/'opening-sync.json').read_bytes())
    assert len(caption_rows) == len(rows) and sync['sha256'] == rows[0]['sha256']
    claim_cue = next(c['seconds'] for c in sync['cues'] if c['text'] == 'and found problems')
    vtt, transcript = ['WEBVTT',''], ['# Big Paper Audit','']
    clock = 0
    last = outro()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        audio = tmp/'sound.wav'
        scenes=[]
        with wave.open(str(audio),'wb') as track:
            track.setparams((1,2,sr,0,'NONE','not compressed'))
            for i,row in enumerate(rows):
                lead = .65 if 1 <= i <= len(CASE_IDS) else .18
                tail = 1.05 if i < len(SCENES)-1 else 2.6
                with wave.open(str(args.voice/row['file']),'rb') as w:
                    assert w.getparams()[:3]==(1,2,sr)
                    duration = w.getnframes()/sr
                    frames = math.ceil((lead+duration+tail)*FPS)
                    track.writeframes(bytes(2*round(lead*sr)))
                    track.writeframes(w.readframes(w.getnframes()))
                cues = [(c['start'], c['end'], caption_lines(c['text'])) for c in caption_rows[i]]
                previous_end = 0
                for start, end, _ in cues:
                    assert previous_end <= start < end <= duration + .001
                    previous_end = end
                for start,end,txt in cues:
                    vtt.extend([stamp(clock/FPS+lead+start)+' --> '+stamp(clock/FPS+lead+end),txt,''])
                transcript.extend([f"**{stamp(clock/FPS)[:8]} · {SCENES[i]}**",row['text'],''])
                scenes.append((i,frames,lead,duration,cues))
                clock+=frames
                track.writeframes(bytes(2*(round(clock*sr/FPS)-track.getnframes())))
        cap=tmp/'captions.vtt'
        cap.write_text('\n'.join(vtt)+'\n')
        dest=tmp/'launch.mp4'
        cmd=[args.ffmpeg,'-nostdin','-hide_banner','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24',
             '-s','1280x720','-r',str(FPS),'-i','pipe:0','-i',str(audio),'-map','0:v','-map','1:a',
             '-c:v','libx264','-crf','18','-preset','veryfast','-vf','scale=out_color_matrix=bt709',
             '-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
             '-c:a','aac','-b:a','96k','-metadata:s:a:0','language=eng','-metadata','title=Big Paper Audit',
             '-metadata','comment=Alba synthetic voice, University of Edinburgh, CC BY 4.0. https://doi.org/10.7488/ds/2506',
             '-movflags','+faststart',str(dest)]
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
            for i,frames,lead,duration,cues in scenes:
                for j in range(frames):
                    voice_time=j/FPS-lead
                    if i == 0:
                        im = grid.frame(voice_time, rows[0]['sentence_cues'], claim_cue)
                    elif i <= len(CASE_IDS):
                        im = render_case(CASE_IDS[i-1], max(0., voice_time), duration)
                    else:
                        im = last.copy()
                    msg=next((txt for a,b,txt in cues if a<=voice_time<b),None)
                    im.paste(caption_band(msg), (0, CAPTION_TOP))
                    enc.stdin.write(im.tobytes())
            enc.stdin.close()
            if enc.wait(): raise RuntimeError('launch film encode failed')
        subprocess.run([args.ffmpeg,'-nostdin','-v','error','-xerror','-i',str(dest),'-map','0:v','-map','0:a','-f','null','-'],check=True)
        text=tmp/'transcript.md';text.write_text('\n'.join(transcript)+f'\nhttps://{REPO}\n')
        with tempfile.TemporaryDirectory(dir=args.output.parent) as install:
            for src,out in [(cap,args.output.with_suffix('.vtt')),(text,args.output.with_suffix('.md')),(dest,args.output)]:
                copy=Path(install)/out.name
                shutil.copyfile(src,copy); copy.replace(out)
        print(f'{args.output} · {clock/FPS:.2f}s · {clock} frames')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('register',type=Path);p.add_argument('voice',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--ffmpeg',default='ffmpeg');build(p.parse_args())
