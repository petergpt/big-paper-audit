# Rebuild the launch film

The first frame shows the complete chart of 1,000 papers. Each bar is highlighted as its count is spoken. They show the 855 papers with an error of any severity, the 446 with a material or critical error and the 97 where an error undermined a main conclusion. The five comparisons that follow use the measurements in the case records. [Economics](../../docs/cases/56.md) · [Statistics](../../docs/cases/37.md) · [Social science](../../docs/cases/54.md) · [Materials science](../../docs/cases/67.md) · [Astronomy](../../docs/cases/154.md)

The closing chart follows one dot per paper from error severity to citation count. Colour records the highest grade of a publication finding on that paper. The eight papers without a verified citation count form their own group. Of the 180 papers with at least 10,000 citations, 78 had a material or critical publication finding.

The $7,000 estimate covers the original audit, the independent re-audit and their follow-up checks at standard API prices. [Cost calculation](../../docs/review-cost.md)

## Play the film

Open the MP4 in a video player, or download the HTML file and open it in a browser. The HTML plays offline and includes the narration, fonts, graphics and subtitles. Its audio controls play, pause and seek through the animation. [MP4](../../media/launch.mp4) · [Standalone HTML](../../media/launch.html) · [Transcript](../../media/transcript.md) · [WebVTT captions](../../media/launch.vtt)

## Build from source

Use Python 3.11 or newer with Pillow, Node.js 18 or newer, Chrome or Chromium with headless mode, and FFmpeg 5.1 or newer with PNG decoding, image2pipe, libx264 and AAC. From the repository root, run

```sh
python3 src/film/build_film.py data/register.json src/film/narration film-output/launch.mp4
```

The command writes the MP4, a standalone HTML player, a Markdown transcript and WebVTT captions. Use `--chrome` or `--ffmpeg` to specify an executable path. The builder reads the public register, checks the counts and narration, then renders the HTML canvas once per video frame at 24 fps. It decodes the complete MP4 and verifies the frame count. Encoder, browser and font-rendering versions can affect the output bytes. [Published checksums](../../media/checksums.json)

[Player template](player.html) · [Opening chart and timeline](sequence.js) · [First two cases](case-pair.js) · [Economics scatterplot data](film-assets/figure6-workbook.csv) · [Last three cases](case-trio.js) · [Paper dots by severity and citations](paper-dots.js) · [Narration script](narration/script.json) · [Caption timing](narration/caption-cues.json) · [Credits](../../NOTICES.md)

The film prints two spot inks on a cream background and labels each case with the paper’s OpenAlex citation count on 28 November 2026. To regenerate the README chart and five case figures from the published film, run `python3 src/film/export_figures.py` from the repository root.
