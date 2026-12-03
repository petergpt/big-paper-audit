"""Build the offline canvas player, transcript, WebVTT and narrated H.264 film.

Install Python 3.11+ with Pillow, Node.js 18+, Chrome or Chromium, and FFmpeg
5.1+ with image2pipe, PNG decoding, libx264 and AAC. From the repository root:

    python3 src/film/build_film.py data/register.json src/film/narration out/launch.mp4

Append --ffmpeg or --chrome to select a local executable. No npm install or
network access is needed to build. Encoder and font-library versions can affect
output bytes.
"""

import argparse
import base64
from collections import Counter
import csv
import hashlib
from io import BytesIO
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import wave

from PIL import ImageFont

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "film-assets"
CAPTION_FONT = "SourceSans3[wght].ttf"
SCRIPTS = ("motion.js", "case-pair.js", "case-trio.js", "case-astronomy.js", "paper-plot.js", "paper-dots.js", "sequence.js")
FPS = 24
CASE_CHAPTERS = json.loads((HERE / "case-chapters.json").read_text(encoding="utf-8"))
SCENES = ("The audit", "The papers by citation count", *(case["name"] for case in CASE_CHAPTERS), "Explore the audit")
CASE_IDS = tuple(case["findingId"] for case in CASE_CHAPTERS)
REPO = "https://github.com/petergpt/big-paper-audit"


def paper_data(register):
    claims = register["claims"]
    central = {(c["paperId"], c["id"]) for c in claims if c["role"] == "central"}
    # A material finding can narrow a claim that still holds in part.
    affected = {(c["paperId"], c["id"]) for c in claims
                if c["outcome"] in ("discrepancy", "mixed") and c["coverage"] in ("direct", "partial")}
    discrepancies = Counter(c["paperId"] for c in claims if c["outcome"] == "discrepancy")
    checked = Counter(c["paperId"] for c in claims if c["coverage"] in ("direct", "partial"))
    publication = [f for f in register["findings"] if f["scopeType"] == "publication"]
    serious = [f for f in publication if f["grade"] >= 5]
    main = {f["paperId"] for f in serious if f["impact"] in ("weakened", "overturned")
            and any((f["paperId"], cid) in central for cid in f["claimIds"])}
    max_grade = {}
    for finding in publication:
        pid = finding["paperId"]
        max_grade[pid] = max(max_grade.get(pid, 0), finding["grade"])
    errors = Counter(f["paperId"] for f in publication)
    papers = [
        {"id": p["id"], "field": p["field"], "main": p["id"] in main, "serious": max_grade.get(p["id"], 0) >= 5,
         "maxPublicationGrade": max_grade.get(p["id"], 0), "citationBand": p["citationBand"],
         "any": p["id"] in errors, "discrepancies": discrepancies[p["id"]],
         "checked": checked[p["id"]], "publicationErrors": errors[p["id"]]}
        for p in register["papers"]
    ]
    counts = {
        "papers": (len(papers), 1000),
        "papers cited at least 10,000 times": (sum(p["citationBand"] == "10,000+" for p in papers), 180),
        "such papers with a material or critical publication finding": (
            sum(p["citationBand"] == "10,000+" and p["serious"] for p in papers), 78),
        "distinct papers": (len({p["id"] for p in papers}), 1000),
        "checked claims": (checked.total(), 14408),
        "papers with an affected main claim": (sum(p["main"] for p in papers), 97),
        "serious publication findings": (len(serious), 873),
        "papers with serious publication findings": (sum(p["serious"] for p in papers), 446),
        "publication findings": (sum(p["publicationErrors"] for p in papers), 3348),
        "papers with publication findings": (sum(p["any"] for p in papers), 855),
        "discrepant claims": (sum(p["discrepancies"] for p in papers), 1531),
        "papers with discrepant claims": (sum(p["discrepancies"] > 0 for p in papers), 681),
    }
    for label, (actual, expected) in counts.items():
        if actual != expected:
            raise ValueError(f"Register: expected {expected} {label}, found {actual}")
    cases = {f["id"]: f for f in serious if f["novelty"] == "no_prior_found"}
    for fid in (56, 37, 54, 67, 154):  # The five published case records.
        case = cases.get(fid)
        if not case or not any((case["paperId"], cid) in affected for cid in case["claimIds"]):
            raise ValueError(f"Case #{fid} fails the published film's finding or claim checks")
    featured_ids = {cases[fid]["paperId"] for fid in CASE_IDS}
    for source, paper in zip(register["papers"], papers):
        if paper["id"] in featured_ids:
            if type(source["citations"]) is not int or source["citations"] < 0:
                raise ValueError(f"Missing citation count for {paper['id']}")
            for key in ("citations", "citationDate", "citationSource", "citationUrl"):
                paper[key] = source[key]
    return papers


def stamp(seconds):
    ms = round(seconds * 1000)
    return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02}.{ms%1000:03}"


def caption_lines(text, font):
    """Fit each supplied caption into the canvas subtitle area."""
    width = 1136
    if "\n" in text:
        lines = text.splitlines()
        if len(lines) == 2 and all(font.getlength(line) <= width for line in lines):
            return text
        raise ValueError(f"Edited subtitle does not fit: {text}")
    if font.getlength(text) <= width:
        return text
    choices = []
    words = text.split()
    for i in range(1, len(words)):
        first, second = " ".join(words[:i]), " ".join(words[i:])
        a, b = font.getlength(first), font.getlength(second)
        if max(a, b) <= width:
            penalty = 100 if words[i-1].lower() in ("a", "an", "the", "to", "and", "of", "in") else 0
            bonus = 110 if first.endswith((",", ".", "?")) else 0
            choices.append((abs(a - b) + penalty - bonus, first, second))
    if not choices:
        raise ValueError(f"Subtitle is too long for two lines: {text}")
    _, first, second = min(choices)
    return first + "\n" + second


def validate_cues(cues, label, duration):
    if not isinstance(cues, list) or not cues:
        raise ValueError(f"Missing {label}")
    previous_end = 0
    for cue in cues:
        if not isinstance(cue, dict) or not isinstance(cue.get("text"), str) or not cue["text"].strip():
            raise ValueError(f"Missing text in {label}")
        start, end = cue.get("start"), cue.get("end")
        if (type(start) not in (float, int) or type(end) not in (float, int)
                or not previous_end <= start < end <= duration + 0.001):
            raise ValueError(f"Invalid interval {start}..{end} in {label}")
        previous_end = end


def narration(directory, audio):
    timing = json.loads((directory / "timings.json").read_bytes())
    script = (directory / "script.json").read_bytes()
    rows = timing["scenes"]
    rate = timing["sample_rate_hz"]
    captions = json.loads((directory / "caption-cues.json").read_bytes())["scenes"]
    chart_cues = None
    chart_path = directory / "chart-cues.json"
    if chart_path.exists():
        package = json.loads(chart_path.read_bytes())
        chart_cues = package.get("scenes") if isinstance(package, dict) else None
        if not isinstance(chart_cues, list) or len(chart_cues) != len(rows):
            raise ValueError("Chart cues must describe every narration scene")
    voice = timing["voice_id"]
    if not isinstance(voice, str) or not voice.strip():
        raise ValueError("Missing narration voice_id")
    if hashlib.sha256(script).hexdigest() != timing["script_sha256"]:
        raise ValueError("Narration script digest differs from timings.json")
    if len(rows) != len(SCENES) or len(captions) != len(rows) or json.loads(script) != [r["text"] for r in rows]:
        raise ValueError("Narration, captions and script must describe the same six scenes")

    credit_file = directory / "CREDIT.md"
    credit = credit_file.read_text(encoding="utf-8").strip() if credit_file.is_file() else timing.get("credit", "")
    # The package's opening credit paragraph discloses the voice next to the audio controls.
    first_paragraph = next((p.strip() for p in credit.split("\n\n") if p.strip() and not p.startswith("#")), "")
    info = {"voice_id": voice, "credit": credit, "disclosure": timing.get("disclosure", first_paragraph)}

    font = ImageFont.truetype(str(ASSETS / CAPTION_FONT), 46)
    font.set_variation_by_axes([600])
    scenes = []
    vtt = ["WEBVTT", ""]
    transcript = ["# Big Paper Audit", ""]
    clock = 0
    with wave.open(str(audio), "wb") as track:
        track.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        for i, (name, row, cues) in enumerate(zip(SCENES, rows, captions)):
            path = directory / row["file"]
            wav = path.read_bytes()
            if hashlib.sha256(wav).hexdigest() != row["sha256"]:
                raise ValueError(f"Narration digest mismatch: {path}")
            with wave.open(BytesIO(wav), "rb") as clip:
                if clip.getparams()[:4] != (1, 2, rate, row["frames"]):
                    raise ValueError(f"Expected timed mono 16-bit PCM: {path}")
                samples = clip.getnframes()
                pcm = clip.readframes(samples)
                if len(pcm) != samples * 2:
                    raise ValueError(f"Incomplete PCM: {path}")
            duration = samples / rate
            case_index = i - 2
            is_case = 0 <= case_index < len(CASE_IDS)
            lead = 0.65 if is_case else 0.18
            tail = 2.6 if i == len(rows) - 1 else 1.05
            frames = math.ceil((lead + duration + tail) * FPS)
            scene_captions = []
            validate_cues(cues, f"captions in {name}", duration)
            for cue in cues:
                start, end = cue["start"], cue["end"]
                text = caption_lines(cue["text"], font)
                scene_captions.append({"start": start, "end": end, "text": text})
                offset = clock / FPS + lead
                vtt.extend([f"{stamp(offset + start)} --> {stamp(offset + end)}", text, ""])
            transcript.extend([f"**{stamp(clock / FPS)[:8]} · {name}**", row["text"], ""])
            scenes.append(dict(name=name, frames=frames, startFrame=clock, lead=lead,
                               duration=duration, captions=scene_captions))
            if chart_cues is not None:
                validate_cues(chart_cues[i], f"chart cues in {name}", duration)
                scenes[-1]["chartCues"] = chart_cues[i]
            if is_case:
                scenes[-1]["findingId"] = CASE_IDS[case_index]
            clock += frames
            track.writeframesraw(bytes(2 * round(lead * rate)))
            track.writeframesraw(pcm)
            # Round cumulative boundaries to avoid fractional-sample drift at 24 fps.
            track.writeframesraw(bytes(2 * (round(clock * rate / FPS) - track.getnframes())))
    transcript.extend([REPO, "", "## Narration", ""])
    transcript.append(voice_attribution(info) + "\n")
    return scenes, info, "\n".join(vtt) + "\n", "\n".join(transcript)


def data_url(path, mime):
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def player_html(data, audio):
    with (ASSETS / "figure6-workbook.csv").open(encoding="utf-8", newline="") as source:
        points = [[row["workbook_code"], float(row["observed_log_gdp_per_person_vs_us_2000"]),
                   float(row["modelled_log_gdp_per_person_gap_from_timing_vs_us"])]
                  for row in csv.DictReader(source)]
    data = {**data, "economicsPoints": points}
    template = (HERE / "player.html").read_text(encoding="utf-8")
    scripts = "\n;\n".join((HERE / name).read_text(encoding="utf-8") for name in SCRIPTS)
    if re.search(r"</script\b", scripts, re.IGNORECASE):
        raise ValueError("Inline JavaScript contains an unescaped </script tag")
    slots = {
        "__FILM_DATA__": json.dumps(data, separators=(",", ":"), allow_nan=False).replace("<", r"\u003c"),
        "__FILM_JS__": scripts,
        "__GEIST_FONT__": data_url(ASSETS / "Geist[wght].ttf", "font/ttf"),
        "__DISPLAY_FONT__": data_url(ASSETS / "Newsreader[opsz,wght].ttf", "font/ttf"),
        "__CAPTION_FONT__": data_url(ASSETS / CAPTION_FONT, "font/ttf"),
        "__AUDIO_URL__": data_url(audio, "audio/wav"),
    }
    for token in slots:
        if token not in template:
            raise ValueError(f"Missing player.html placeholder {token}")
    return re.sub("|".join(slots), lambda match: slots[match[0]], template)


def voice_attribution(info):
    parts = ["Voice: " + info["voice_id"]]
    if info["disclosure"] and info["disclosure"] not in info["credit"]:
        parts.append(info["disclosure"])
    if info["credit"]:
        parts.append(info["credit"])
    return "\n\n".join(parts)


def encode(ffmpeg, chrome, html, audio, mp4, frames, info):
    cmd = [ffmpeg, "-nostdin", "-hide_banner", "-v", "error", "-xerror",
           "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "png", "-i", "pipe:0",
           "-i", str(audio), "-map", "0:v:0", "-map", "1:a:0",
           "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
           "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-pix_fmt", "yuv420p",
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
           "-color_range", "tv", "-c:a", "aac", "-b:a", "96k", "-metadata:s:a:0", "language=eng",
           "-metadata", "title=Big Paper Audit", "-metadata", "comment=" + voice_attribution(info),
           "-movflags", "+faststart", str(mp4)]
    capture = ["node", str(HERE / "capture.mjs"), chrome, str(html), str(frames)]
    with subprocess.Popen(capture, stdout=subprocess.PIPE) as browser:
        try:
            subprocess.run(cmd, stdin=browser.stdout, check=True)
        except BaseException:
            browser.terminate()
            raise
        finally:
            browser.stdout.close()
        if browser.wait():
            raise RuntimeError("Canvas frame capture failed")

    progress = subprocess.run(
        [ffmpeg, "-nostdin", "-hide_banner", "-v", "error", "-xerror", "-progress", "pipe:1",
         "-i", str(mp4), "-map", "0:v:0", "-map", "0:a:0", "-fps_mode", "passthrough", "-f", "null", "-"],
        check=True, stdout=subprocess.PIPE, text=True,
    ).stdout
    decoded = re.findall(r"^frame=(\d+)$", progress, re.MULTILINE)
    if not decoded or int(decoded[-1]) != frames:
        raise ValueError(f"Expected {frames} decoded frames, got {decoded[-1] if decoded else 'no count'}")


def executable(value, candidates):
    for candidate in ([value] if value else candidates):
        path = shutil.which(candidate)
        if path:
            return path
    raise ValueError("Executable not found: " + (value or " / ".join(candidates)))


def build(args):
    output = args.output.absolute()
    if output.suffix.lower() != ".mp4" or output.with_suffix(".html").resolve() == HERE / "player.html":
        raise ValueError("Choose an output .mp4 whose .html sibling is separate from the source template")
    ffmpeg = executable(args.ffmpeg, ["ffmpeg"])
    chrome = executable(args.chrome, ["chromium", "chromium-browser", "google-chrome", "google-chrome-stable"])
    executable(None, ["node"])
    papers = paper_data(json.loads(args.register.read_bytes()))
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as scratch, tempfile.TemporaryDirectory(dir=output.parent) as staging:
        stage = Path(staging)
        audio = Path(scratch) / "sound.wav"
        scenes, info, vtt, transcript = narration(args.narration, audio)
        frames = sum(s["frames"] for s in scenes)
        data = dict(fps=FPS, frames=frames, scenes=scenes, papers=papers, narration=info)
        html = stage / "film.html"
        html.write_text(player_html(data, audio), encoding="utf-8")
        (stage / "film.vtt").write_text(vtt, encoding="utf-8")
        (stage / "film.md").write_text(transcript, encoding="utf-8")
        mp4 = stage / "film.mp4"
        encode(ffmpeg, chrome, html, audio, mp4, frames, info)
        for suffix in (".html", ".vtt", ".md"):
            (stage / ("film" + suffix)).replace(output.with_suffix(suffix))
        mp4.replace(output)
    print(f"{output} · {frames} decoded frames · {frames / FPS:.3f} s")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("register", type=Path)
    parser.add_argument("narration", type=Path)
    parser.add_argument("output", type=Path, metavar="OUTPUT.mp4")
    parser.add_argument("--ffmpeg", help="FFmpeg executable (default: ffmpeg on PATH)")
    parser.add_argument("--chrome", help="Chrome or Chromium executable (default: search PATH)")
    try:
        build(parser.parse_args())
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError, wave.Error) as error:
        parser.exit(1, f"build_film: {error}\n")


if __name__ == "__main__":
    main()
