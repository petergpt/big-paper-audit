# Rebuild the launch film

Each dot represents one audited paper. The nine rows show the fields. The dots stay in place as the film highlights the 855 papers with an error, the 446 with a serious error and the 97 where an error undermined a main conclusion. The five comparisons that follow use the measurements in the case records. [Ecology](../../docs/cases/500.md) · [Economics](../../docs/cases/22.md) · [Social science](../../docs/cases/164.md) · [Materials science](../../docs/cases/67.md) · [Astronomy](../../docs/cases/154.md)

The opening estimate of about $7,000, or $7 per paper, covers the original audit, the independent re-audit and their follow-up checks at standard API prices. [Cost calculation](../../docs/review-cost.md)

## Play the film

Open the MP4 in a video player, or download the HTML file and open it in a browser. The HTML plays offline and includes the narration, fonts, graphics and subtitles. Its audio controls play, pause and seek through the animation. [MP4](../../media/launch.mp4) · [Standalone HTML](../../media/launch.html) · [Transcript](../../media/transcript.md) · [WebVTT captions](../../media/launch.vtt)

## Build from source

Use Python 3.11 or newer with Pillow, Node.js 18 or newer, Chrome or Chromium with headless mode, and FFmpeg 5.1 or newer with PNG decoding, image2pipe, libx264 and AAC. From the repository root, run

```sh
python3 src/film/build_film.py data/register.json src/film/narration film-output/launch.mp4
```

The command writes the MP4, a standalone HTML player, a Markdown transcript and WebVTT captions. Use `--chrome` or `--ffmpeg` to specify an executable path. The builder reads the public register, checks the counts and narration, then renders the HTML canvas once per video frame at 24 fps. It decodes the complete MP4 and verifies the frame count. Encoder, browser and font-rendering versions can affect the output bytes. [Published checksums](../../media/checksums.json)

[Player template](player.html) · [Paper counts by field](paper-plot.js) · [Opening and timeline](sequence.js) · [First two cases](case-pair.js) · [Last three cases](case-trio.js) · [Narration script](narration/script.json) · [Caption timing](narration/caption-cues.json) · [Credits](../../NOTICES.md)
