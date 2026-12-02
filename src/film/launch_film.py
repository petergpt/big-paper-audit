"""Build the public launch cut from the public register and the timed Alba narration."""
import argparse
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
import wave

from PIL import Image, ImageDraw, ImageOps
from film_style import face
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


INK = "#302623"
COPPER = "#94422D"
PINE = "#105B50"
PLATES = Path(__file__).with_name("film-assets") / "v15"


def write(draw, xy, text, size, role="body", color=INK, anchor="ls"):
    draw.text(xy, text, fill=color, font=face(size, role), anchor=anchor)


@lru_cache(maxsize=1)
def paper_art():
    with Image.open(PLATES / "paper.jpg") as source:
        return ImageOps.fit(source.convert("RGB"), (1600, 900), method=Image.Resampling.LANCZOS)


def paper_frame(amount):
    """Move through one photographic shot, keeping the fan's lower-right fold in view."""
    art = paper_art()
    zoom = 1.005 + .085 * amount
    width, height = art.width / zoom, art.height / zoom
    left = (art.width - width) * .77
    top = (art.height - height) * .41
    return art.resize((1280, 720), Image.Resampling.BILINEAR,
                      box=(left, top, left + width, top + height))


class Opening:
    def __init__(self, data, sync, intro):
        central = {(c["paperId"], c["id"]) for c in data["claims"] if c["role"] == "central"}
        publication = [f for f in data["findings"] if f["scopeType"] == "publication"]
        serious = [f for f in publication if f["grade"] >= 5]
        affected = {f["paperId"] for f in serious if f["impact"] in ("weakened", "overturned")
                    and any((f["paperId"], cid) in central for cid in f["claimIds"])}
        checked = sum(c["coverage"] in ("direct", "partial") for c in data["claims"])
        self.papers = len(data["papers"])
        self.average = round(checked / self.papers)
        self.main = len(affected)
        self.material = len({f["paperId"] for f in serious})
        self.serious_errors = len(serious)
        self.errors = len(publication)
        self.with_errors = len({f["paperId"] for f in publication})
        assert (self.papers, checked, self.main, self.material, self.serious_errors,
                self.errors, self.with_errors) == (1000, 14408, 97, 446, 873, 3348, 855)
        timed = {cue["text"]:cue["seconds"] for cue in sync["cues"]}
        self.starts = (timed["a thousand"], timed["ninety-seven"], timed["Nearly half"],
                       timed["three thousand three hundred and forty-eight"],
                       timed["eight hundred and fifty-five"], intro["sentence_cues"][-1]["start_seconds"])
        self.duration = intro["duration_seconds"]

    @lru_cache(maxsize=6)
    def metric(self, stage):
        layer = Image.new("RGBA", (730, 330))
        if stage == 5:
            return layer
        d = ImageDraw.Draw(layer)
        entries = (
            (self.papers, "papers", PINE, (f"About {self.average} claims checked per paper",)),
            (self.main, "papers", COPPER, ("where an error weakened", "or overturned a main claim")),
            (self.material, "papers", COPPER, (f"with {self.serious_errors} material or critical errors",)),
            (self.errors, "errors", INK, ("in the papers themselves",)),
            (self.errors, "errors", INK, (f"across {self.with_errors} papers",)),
        )
        number, unit, color, detail = entries[stage]
        numeral = f"{number:,}"
        write(d, (0, 178), numeral, 157, "display", color)
        number_end = face(157,"display").getlength(numeral)
        write(d, (number_end+17, 176), unit, 43, "display", color)
        for i,line in enumerate(detail):
            write(d,(5,239+i*43),line,32,"label",INK)
        return layer

    def frame(self, seconds):
        progress = min(1., max(0., seconds / self.duration))
        im = paper_frame(smooth(progress))
        d = ImageDraw.Draw(im)
        write(d, (62, 144), "Big Paper Audit", 108, "display")
        if seconds < self.starts[0]:
            return im
        stage = max(i for i,start in enumerate(self.starts) if seconds >= start)
        current = self.metric(stage)
        change = smooth((seconds - self.starts[stage]) / .42)
        if change < 1:
            previous = self.metric(stage-1) if stage else self.metric(5)
            # Slide type through a short optical dissolve on a single continuous shot.
            if stage == 4:
                composite = Image.blend(previous, current, change)
            else:
                prev_shift = Image.new("RGBA", current.size)
                next_shift = Image.new("RGBA", current.size)
                prev_shift.paste(previous,(0,-round(8*change)))
                next_shift.paste(current,(0,round(10*(1-change))))
                composite = Image.blend(prev_shift, next_shift, change)
            current = composite
        im.paste(current, (62, 201), current)
        return im


def outro(seconds, duration):
    progress = min(1., max(0., seconds / duration))
    im = paper_frame(1 - .75*smooth(progress))
    d = ImageDraw.Draw(im)
    write(d, (61, 240), "Big Paper Audit", 107, "display")
    write(d, (69, 341), REPO, 43, "label", PINE)
    return im


CAPTION_SIZE = 46
CAPTION_WIDTH = 1136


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


@lru_cache(maxsize=2)
def caption_veil(dark):
    # Feather contrast into the underlying scene. No rectangular subtitle panel.
    shade = "#151717" if dark else "#FAF6EF"
    maximum = .85 if dark else .90
    values = [round(255*maximum*smooth((y-568)/94)) for y in range(568,720)]
    alpha = Image.new("L", (1, len(values)))
    alpha.putdata(values)
    alpha = alpha.resize((1280, len(values)))
    veil = Image.new("RGB", alpha.size, shade)
    return veil, alpha


@lru_cache(maxsize=96)
def caption_ink(message, dark):
    ink = Image.new("RGBA", (1280, 142))
    d = ImageDraw.Draw(ink)
    lines = message.splitlines()
    for i,line in enumerate(lines):
        center = 79 + (i - (len(lines)-1)/2) * 49
        font = face(CAPTION_SIZE, "caption")
        color = "#FFFDF6" if dark else "#1E2423"
        d.text((640, center), line, fill=color, font=font, anchor="mm",
               stroke_width=1 if dark else 0, stroke_fill="#343631")
    return ink


def subtitles(im, message, dark):
    veil, alpha = caption_veil(dark)
    im.paste(veil, (0, 568), alpha)
    if message:
        ink = caption_ink(message, dark)
        im.paste(ink, (0,578), ink)


def build(args):
    register = json.loads(args.register.read_bytes())
    for fid in CASE_IDS:
        f = next(x for x in register['findings'] if x['id']==fid)
        assert f['scopeType'] == 'publication' and f['grade'] >= 5 and f['novelty'] == 'no_prior_found'
        assert any(c['id'] in f['claimIds'] and c['outcome'] == 'discrepancy'
                   for c in register['claims'] if c['paperId'] == f['paperId'])
    timing = json.loads((args.voice/'timings.json').read_bytes())
    script = (args.voice/'script.json').read_bytes()
    assert timing['voice_id']==VOICE and hashlib.sha256(script).hexdigest()==timing['script_sha256']
    rows = timing['scenes']
    assert len(rows) == len(SCENES) and len(rows[0]['sentence_cues']) == 5
    sr = timing['sample_rate_hz']
    caption_rows = json.loads((args.voice/'caption-cues.json').read_bytes())['scenes']
    sync = json.loads((args.voice/'opening-sync.json').read_bytes())
    assert len(caption_rows) == len(rows) and sync['sha256'] == rows[0]['sha256']
    opening = Opening(register, sync, rows[0])
    vtt, transcript = ['WEBVTT',''], ['# Big Paper Audit','']
    clock = 0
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
                        im = opening.frame(voice_time)
                    elif i <= len(CASE_IDS):
                        im = render_case(CASE_IDS[i-1], max(0., voice_time), duration)
                    else:
                        im = outro(voice_time, duration)
                    msg=next((txt for a,b,txt in cues if a<=voice_time<b),None)
                    subtitles(im, msg, dark=i in (1, 3, 5))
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
