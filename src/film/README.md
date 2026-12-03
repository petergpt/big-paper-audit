# Rebuild the launch film

The film opens on the results for all 1,000 audited papers. The three bars share a scale. The narration highlights the 855 papers with at least a minor error and the 97 where an error undermined a main conclusion. The middle bar shows the 446 papers with a material or critical publication finding.

The second chapter follows the same 1,000 dots from error severity to citation count. Each dot keeps the colour of its paper’s most serious publication finding. The eight papers without a verified citation count form their own group. Of the 180 papers with at least 10,000 citations, 78 had a material or critical finding.

## Three findings from the film

In the economics chapter, the paper attributes at least a quarter of the income gap to later technology adoption. Its spreadsheet gives 15.5%, which the audit reproduced. [Economics case and calculation](../../docs/cases/56.md)

In the materials science chapter, the paper reports more than ten billion candidates. Counting each combination of ions and proportions once leaves 5.7 billion distinct candidates. [Materials science case and calculation](../../docs/cases/67.md)

In the astronomy chapter, Teachey and Kipping compared a planet with a moon to a planet alone whose transit time could vary. The published comparison favoured the moon model by over 7,000 to 1. The chart places the workshop and final model scores on the same log-evidence scale. The moon model’s score barely changed. The planet without a moon gained support, leaving the moon model ahead by about 27 to 1 in the final calculation. [Astronomy case and calculation](../../docs/cases/154.md)

## Play the film

Open the MP4 in a video player, or download the standalone HTML and open it in a browser. The HTML contains the narration, charts, fonts and subtitles. Under **Transcript and chapters**, each heading seeks to the start of its chapter. The second chapter includes separate buttons for the severity and citation views. The three case chapters link to the papers and their dated OpenAlex citation counts. [MP4](../../media/launch.mp4) · [Standalone HTML](../../media/launch.html) · [Transcript](../../media/transcript.md) · [WebVTT captions](../../media/launch.vtt)

## Build from source

Use Python 3.11 or newer with Pillow, Node.js 18 or newer, Chrome or Chromium with headless mode, and FFmpeg 5.1 or newer with PNG decoding, image2pipe, libx264 and AAC. Run this command from the repository root.

```sh
python3 src/film/build_film.py data/register.json src/film/narration film-output/launch.mp4
```

The command checks the register totals, validates each WAV against its recorded SHA-256 and PCM format, and writes the MP4, HTML, Markdown transcript and WebVTT. It renders the canvas at 24 frames per second and decodes the MP4 to verify its frame count. Use `--chrome` or `--ffmpeg` to select an executable. Encoder, browser and font-rendering versions can affect the output bytes. [Published checksums](../../media/checksums.json)

The narration directory supplies six mono 16-bit PCM WAVs at one sample rate. Its `timings.json` records the actual `voice_id`, script digest, WAV filenames, checksums, sample rate and frame counts. The opening prose paragraph of `CREDIT.md` appears beside the player controls unless the timings file supplies a separate `disclosure`. The player, transcript and MP4 carry the package’s voice attribution. [Narration script](narration/script.json) · [Timing manifest](narration/timings.json) · [Voice credit](narration/CREDIT.md)

Chart and navigation cues use the display text in `caption-cues.json`. Each chapter has an ordered list of captions with `start` and `end` in seconds from the start of its WAV. The canvas receives time on that same clock. It matches caption prefixes after normalising whitespace. For example, the opening uses “855 had” and “In 97,”. The dots chapter starts regrouping at “Even among papers cited 10,000 times or more,”. The citation-view button seeks to the settled layout at “we found material or critical errors.” Each corresponding WebVTT time includes the chapter start and the audio lead-in. [Caption cues](narration/caption-cues.json) · [Timeline](sequence.js) · [Dot chart](paper-dots.js)

To regenerate the desktop and mobile overview charts and the film figures for findings 56, 67 and 154, run `python3 src/film/export_figures.py` with the published HTML and MP4 in `media/`. It identifies each case by its finding ID and writes the settled chart to its existing file in `media/figures/`. Add `--finding 154` to export the settled astronomy figure alone. The [statistics](../../docs/cases/37.md) and [social science](../../docs/cases/54.md) case pages include their own figures.
