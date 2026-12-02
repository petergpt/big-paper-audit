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
import textwrap
import wave

from PIL import Image, ImageDraw
from five_claims_overview import BG, FG, GOLD, MINT, MUTED, RED, _font, render_overview
from launch_cases import render_case

FPS = 24
CASE_IDS = (22, 18, 37)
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
    def __init__(self, data):
        central = {(c['paperId'], c['id']) for c in data['claims'] if c['role'] == 'central'}
        pub = [f for f in data['findings'] if f['scopeType'] == 'publication']
        material = [f for f in pub if f['grade'] >= 5]
        outcomes = [f for f in material if f['impact'] in ('weakened', 'overturned')
                    and any((f['paperId'], c) in central for c in f['claimIds'])]
        groups = [outcomes, [f for f in outcomes if f['impact'] == 'overturned'], material, pub]
        self.sets = [{f['paperId'] for f in rows} for rows in groups]
        assert [len(g) for g in self.sets] == [97,46,446,855]
        # Keep every paper in the same position as the definition changes.
        self.ids = sorted((p['id'] for p in data['papers']), key=lambda p: (
            p not in self.sets[1], p not in self.sets[0], p not in self.sets[2], p not in self.sets[3], p))
        assert len(self.ids) == 1000

    @lru_cache(maxsize=4)
    def image(self, idx):
        selected = self.sets[idx]
        titles = [("A central claim weakened", "or overturned"), ("A central claim", "overturned"),
                  ("A material or", "critical error"), ("At least", "one error")]
        color = (MINT, MINT, GOLD, RED)[idx]
        im = Image.new('RGB', (1280,720), BG)
        d = ImageDraw.Draw(im)
        write(d,68,86,"Big Paper Audit",30,MUTED)
        write(d,62,235,str(len(selected)),136,color,True)
        write(d,70,325,"of 1,000 papers",40)
        for line,txt in enumerate(titles[idx]): write(d,70,435+line*56,txt,46,FG,True)
        for i,pid in enumerate(self.ids):
            row,col = divmod(i,40)
            x,y = 528+17*col,120+17*row
            if pid in selected: d.rounded_rectangle((x,y,x+11,y+14),radius=2,fill=color)
            else: d.rounded_rectangle((x,y,x+11,y+14),radius=2,outline="#54606c")
        return im

    def frame(self, seconds, sentence_cues):
        cues = [v['start_seconds'] for v in sentence_cues]
        idx = max([i for i,t in enumerate(cues) if seconds>=t] or [0])
        if idx and seconds-cues[idx]<.55:
            return Image.blend(self.image(idx-1), self.image(idx), smooth((seconds-cues[idx])/.55))
        return self.image(idx).copy()


def outro():
    im = Image.new('RGB',(1280,720),BG)
    d = ImageDraw.Draw(im)
    write(d,640,236,"Big Paper Audit",91,FG,True,"mm")
    write(d,640,354,REPO,44,MINT,anchor="mm")
    write(d,640,440,"Papers, findings and evidence",30,MUTED,anchor="mm")
    return im


def split_cues(row):
    ans = []
    for s in row['sentence_cues']:
        words=s['text'].split()
        count=len(words)
        chunks=max(1, math.ceil(len(s['text'])/98))
        consumed=0
        for left in range(chunks,0,-1):
            stop=count
            if left>1:
                target=(count-consumed)/left
                choices=range(max(consumed+3,consumed+round(target)-4),
                              min(count-3*(left-1),consumed+round(target)+4)+1)
                def penalty(i):
                    clause=words[i-1].endswith((',', ';')) or words[i].lower() in ('and','but','yet')
                    return abs(i-consumed-target) - 2.5*clause
                stop=min(choices,key=penalty)
            phrase=words[consumed:stop]
            display=' '.join(phrase)
            if len(display)>54:
                cut=min(range(1,len(phrase)), key=lambda i: abs(
                    len(' '.join(phrase[:i]))-len(' '.join(phrase[i:]))))
                display=' '.join(phrase[:cut])+'\n'+' '.join(phrase[cut:])
            dur = s['end_seconds']-s['start_seconds']
            start = s['start_seconds'] + dur*consumed/count
            consumed=stop
            end = s['start_seconds'] + dur*consumed/count
            ans.append((start,end,display))
    return ans


def subtitles(im, message):
    if not message: return
    d = ImageDraw.Draw(im)
    lines = message.splitlines()
    for idx,line in enumerate(lines):
        y = 672 + (idx-(len(lines)-1)/2)*33
        write(d,640,y,line,27,FG,anchor="mm")


def build(args):
    register = json.loads(args.register.read_bytes())
    grid = PaperGrid(register)
    for fid in CASE_IDS:
        f = next(x for x in register['findings'] if x['id']==fid)
        assert f['scopeType']=='publication' and f['grade']>=8 and f['novelty']=='no_prior_found'
    timing = json.loads((args.voice/'timings.json').read_bytes())
    script = (args.voice/'script.json').read_bytes()
    assert timing['voice_id']==VOICE and hashlib.sha256(script).hexdigest()==timing['script_sha256']
    rows = timing['scenes']
    assert len(rows)==6
    sr = timing['sample_rate_hz']
    cards = ['The papers','The checks','Economics','Statistics','Statistical computing','Explore the audit']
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
                lead = 1.2 if 2<=i<=4 else .18
                tail = 1.55 if 2<=i<=4 else 2.4 if i==5 else .35
                with wave.open(str(args.voice/row['file']),'rb') as w:
                    assert w.getparams()[:3]==(1,2,sr)
                    duration = w.getnframes()/sr
                    frames = math.ceil((lead+duration+tail)*FPS)
                    track.writeframes(bytes(2*round(lead*sr)))
                    track.writeframes(w.readframes(w.getnframes()))
                cues = split_cues(row)
                for start,end,txt in cues:
                    vtt.extend([stamp(clock/FPS+lead+start)+' --> '+stamp(clock/FPS+lead+end),txt,''])
                transcript.extend([f"**{stamp(clock/FPS)[:8]} · {cards[i]}**",row['text'],''])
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
        blank=Image.new('RGB',(1280,720),BG)
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
            for i,frames,lead,duration,cues in scenes:
                for j in range(frames):
                    voice_time=j/FPS-lead
                    t=min(1,max(0,voice_time/duration))
                    if i==0:
                        im=grid.frame(voice_time,rows[0]['sentence_cues'])
                    elif i==1:
                        if t<.30: chart=render_overview(0, .76, register)
                        elif t<.78: chart=render_overview(1,(t-.30)/.48,register)
                        else: chart=render_overview(2,min(.53,(t-.78)/.22*.53),register)
                        im=blank.copy()
                        im.paste(chart.resize((1184,666), Image.Resampling.LANCZOS),(48,-25))
                    elif i<5:
                        scene_progress=(max(-1.15,min(duration+1.20,voice_time))+1.15)/(1.15+duration+1.20)
                        im=render_case(CASE_IDS[i-2],scene_progress)
                    else: im=last.copy()
                    if i>=2 and j<8: im=Image.blend(blank,im,smooth(j/7))
                    if i<5 and j>frames-8: im=Image.blend(im,blank,smooth((j-frames+8)/7))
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
