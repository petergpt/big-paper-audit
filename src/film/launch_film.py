"""Build the public launch cut from the public register and the timed Alba narration."""
import argparse
from collections import Counter
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import wave

from PIL import Image, ImageDraw
from film_style import BG, FG, GOLD, MINT, MUTED, RED, RULE, _font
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


def write(draw, x, y, text, size, color=FG, serif=False, anchor="lm"):
    draw.text((x, y), text, fill=color, font=_font(size, serif), anchor=anchor)


class PaperGrid:
    """A persistent tile for each paper. Each gold dot is one failed claim check."""

    def __init__(self, data):
        central = {(c["paperId"], c["id"]) for c in data["claims"] if c["role"] == "central"}
        self.affected = {f["paperId"] for f in data["findings"]
                         if f["scopeType"] == "publication" and f["grade"] >= 5
                         and f["impact"] in ("weakened", "overturned")
                         and any((f["paperId"], cid) in central for cid in f["claimIds"])}
        self.failures = Counter(c["paperId"] for c in data["claims"] if c["outcome"] == "discrepancy")
        self.ids = [p["id"] for p in data["papers"]]
        assert (len(self.ids), len(self.affected), self.failures.total(), len(self.failures)) == (1000, 97, 1531, 681)
        assert max(self.failures.values()) <= 9

    @lru_cache(maxsize=3)
    def image(self, stage):
        im = Image.new("RGB", (1280, 720), BG)
        d = ImageDraw.Draw(im)
        write(d, 640, 74, "Big Paper Audit", 132, FG, True, "mm")
        d.line((64, 167, 1216, 167), fill=RULE, width=2)
        labels = (
            (f"{len(self.ids):,}", FG, ("papers audited",)),
            (str(len(self.affected)), MINT, ("papers where errors", "weakened or overturned", "a main claim")),
            (f"{self.failures.total():,}", GOLD, ("claims failed a check", f"across {len(self.failures)} papers")),
        )
        number, color, lines = labels[stage]
        write(d, 64, 320, number, 125, color, True)
        for i, line in enumerate(lines):
            write(d, 70, 425 + 47*i, line, 36, FG)
        for i, pid in enumerate(self.ids):
            row, col = divmod(i, 40)
            x, y = 565 + 16.5*col, 205 + 15*row
            x = round(x)
            if stage == 0:
                d.rounded_rectangle((x, y, x+12, y+12), 2, fill="#92a0aa")
            elif stage == 1 and pid in self.affected:
                d.rounded_rectangle((x, y, x+12, y+12), 2, fill=MINT)
            elif stage == 2 and self.failures[pid]:
                d.rounded_rectangle((x, y, x+12, y+12), 2, fill="#534632")
            else:
                d.rounded_rectangle((x, y, x+12, y+12), 2, outline=RULE)
            if stage == 2:
                for j in range(self.failures[pid]):
                    dy, dx = divmod(j, 3)
                    px, py = x+2+3*dx, y+2+3*dy
                    d.rectangle((px, py, px+2, py+2), fill=GOLD)
        return im

    def frame(self, seconds, sentence_cues):
        # The first two sentences count papers. The third introduces individual claims,
        # and the fourth gives the result in those same paper positions.
        starts = (0, sentence_cues[1]["start_seconds"], sentence_cues[3]["start_seconds"])
        stage = max([0] + [i for i, start in enumerate(starts) if seconds >= start])
        progress = (seconds - starts[stage]) / .65
        if stage == 0 or progress >= 1:
            return self.image(stage).copy()
        return Image.blend(self.image(stage-1), self.image(stage), smooth(progress))


def outro():
    im = Image.new("RGB", (1280, 720), BG)
    d = ImageDraw.Draw(im)
    write(d, 640, 268, "Big Paper Audit", 102, FG, True, "mm")
    write(d, 640, 395, REPO, 48, MINT, anchor="mm")
    return im


# Keep each spoken number together. The screen uses digits so viewers can read
# the value while they watch the change. Time each part by its spoken length.
NUMERALS = {
    "one thousand five hundred and thirty-one": "1,531",
    "six hundred and eighty-one": "681",
    "four hundred and forty-eight million": "448 million",
    "three hundred and twenty-eight million": "328 million",
    "sixty-one million": "61 million", "thirty-nine million": "39 million",
    "thirty-two billion": "32 billion", "six billion": "6 billion",
    "seven thousand to one": "7,000 to 1", "twenty-seven to one": "27 to 1",
    "twenty per cent": "20%", "a thousand": "1,000", "one thousand": "1,000",
    "ninety-seven": "97",
}
NUMBER_WORDS = re.compile(r"\b(" + "|".join(sorted(NUMERALS, key=len, reverse=True)) + r")\b", re.I)


def caption_words(sentence):
    # Use a placeholder so punctuation stays attached to the right number.
    numbered = []
    def record(match):
        phrase = match[0].lower()
        numbered.append((NUMERALS[phrase], len(phrase.split())))
        return f"~{len(numbered)-1}~"
    result = []
    for word in NUMBER_WORDS.sub(record, sentence).split():
        placeholder = re.search(r"~(\d+)~", word)
        if placeholder:
            label, weight = numbered[int(placeholder[1])]
            result.append((word.replace(placeholder[0], label), weight))
        else:
            result.append((word, 1))
    return result


def split_cues(row):
    cues = []
    for sentence in row["sentence_cues"]:
        tokens = caption_words(sentence["text"])
        duration = sentence["end_seconds"] - sentence["start_seconds"]
        total = sum(weight for _, weight in tokens)
        used = 0
        while tokens:
            text = " ".join(word for word, _ in tokens)
            end = len(tokens)
            if len(text) > 82:
                target = min(68, len(text)/2)
                def score(i):
                    phrase = " ".join(word for word, _ in tokens[:i])
                    return abs(len(phrase)-target) - 12*phrase.endswith(",")
                end = min(range(1,len(tokens)), key=score)
            group, tokens = tokens[:end], tokens[end:]
            words = [word for word, _ in group]
            display = " ".join(words)
            if _font(30).getlength(display) > 940 and len(words) > 1:
                split = min(range(1, len(words)), key=lambda i:
                            abs(len(" ".join(words[:i]))-len(" ".join(words[i:]))))
                display = " ".join(words[:split])+"\n"+" ".join(words[split:])
            start = sentence["start_seconds"] + duration*used/total
            used += sum(weight for _, weight in group)
            stop = sentence["start_seconds"] + duration*used/total
            cues.append((start, stop, display))
    return cues


def subtitles(im, message):
    if not message: return
    d = ImageDraw.Draw(im)
    lines = message.splitlines()
    for idx,line in enumerate(lines):
        y = 672 + (idx-(len(lines)-1)/2)*33
        write(d,640,y,line,30,FG,anchor="mm")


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
                cues = split_cues(row)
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
                        im = grid.frame(voice_time, rows[0]['sentence_cues'])
                    elif i <= len(CASE_IDS):
                        im = render_case(CASE_IDS[i-1], j/FPS, frames/FPS)
                    else:
                        im = last.copy()
                    msg=next((txt for a,b,txt in cues if a<=voice_time<b),None)
                    subtitles(im,msg)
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
