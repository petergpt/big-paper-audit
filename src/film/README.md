# Big Paper Audit films

## Science Reporter one-take in the illustrated README

The README features the v35 Science Reporter cut. Qwen3-TTS VoiceDesign supplied the fictional voice, and Qwen3-TTS Base generated the complete narration in one call. The transcript includes the voice and software credits. [Watch the MP4](../../media/readme/science-reporter-one-take.mp4) · [Offline player](../../media/readme/science-reporter-one-take.html) · [Transcript and credits](../../media/readme/science-reporter-one-take.md) · [Captions](../../media/readme/science-reporter-one-take.vtt)

From the repository root, use FFmpeg to extract the README preview and poster from this MP4. Then use Python with beautifulsoup4 and markdown-it-py to rebuild the illustrated README from the public Markdown and local assets.

```sh
python3 src/film/export_readme_preview.py
python3 src/illustrated_readme/build.py --root . --output readme/index.html
```

## Original launch film

The opening follows three nested groups in the same 1,000 audited papers. The fixed grid first highlights the 855 papers with at least a minor publication error. It narrows to the 446 with a material or critical error and then to the 97 where an error undermined a main conclusion.

The second chapter regroups the same 1,000 papers by citation count. Each paper keeps its identity as it moves between groups. The eight papers without a verified count have their own row. The chart selects the 180 papers with at least 10,000 citations and then highlights the 78 **of those 180** with a material or critical error.

### Three findings from the film

In the economics chapter, the paper attributes at least a quarter of the income gap to later technology adoption. Its spreadsheet gives 15.5%, which the audit reproduced. [Economics case and calculation](../../docs/cases/56.md)

In the materials science chapter, the paper reports more than ten billion candidates. Counting each combination of ions and proportions once leaves 5.7 billion distinct candidates. [Materials science case and calculation](../../docs/cases/67.md)

In the astronomy chapter, Teachey and Kipping compared a planet with a moon to a planet alone whose transit time could vary. The published comparison favoured the moon model by over 7,000 to 1. The chart places the workshop and final model scores on the same log-evidence scale. The moon model’s score barely changed. The planet without a moon gained support, leaving the moon model ahead by about 27 to 1 in the final calculation. [Astronomy case and calculation](../../docs/cases/154.md)

### Play the original launch film

Open the MP4 in a video player, or download the standalone HTML and open it in a browser. The HTML contains the narration, charts, fonts and subtitles. Under **Transcript and chapters**, each heading seeks to the start of its chapter. The second chapter includes separate buttons for the severity and citation views. Each case keeps its field, authors, year and citation count below the chart, inside the 590-pixel figure crop. Its transcript entry links to the paper and the dated OpenAlex count. [MP4](../../media/launch.mp4) · [Standalone HTML](../../media/launch.html) · [Transcript](../../media/transcript.md) · [WebVTT captions](../../media/launch.vtt)

### Build the original launch film from source

Use Python 3.11 or newer with Pillow, Node.js 18 or newer, Chrome or Chromium with headless mode, and FFmpeg 5.1 or newer with PNG decoding, image2pipe, libx264 and AAC. Run this command from the repository root.

```sh
python3 src/film/build_film.py data/register.json src/film/narration film-output/launch.mp4
```

The command checks the register totals, validates each WAV against its recorded SHA-256 and PCM format, and writes the MP4, HTML, Markdown transcript and WebVTT. It renders the canvas at 24 frames per second and decodes the MP4 to verify its frame count. Use `--chrome` or `--ffmpeg` to select an executable. Encoder, browser and font-rendering versions can affect the output bytes. [Published checksums](../../media/checksums.json)

The narration directory supplies six mono 16-bit PCM WAVs at one sample rate. Its `timings.json` records the actual `voice_id`, script digest, WAV filenames, checksums, sample rate and frame counts. The opening prose paragraph of `CREDIT.md` appears beside the player controls unless the timings file supplies a separate `disclosure`. The player, transcript and MP4 carry the package’s voice attribution. [Narration script](narration/script.json) · [Timing manifest](narration/timings.json) · [Voice credit](narration/CREDIT.md)

Display captions and chart cues both use seconds from the start of the scene’s WAV. The canvas displays `scene.captions`. Charts and navigation use the finer `scene.chartCues` from `chart-cues.json` when supplied and fall back to `scene.captions`. This lets a readable subtitle span multiple visual beats. `filmCue(scene, ...alternativePhrases)` matches whole words across line and cue breaks, folds case, and returns the start of the cue containing the first matched word. Use alternatives for spoken and displayed forms such as “seventy-eight” and “78”. Give quantities that animate separately their own chart cues. The two chart-view buttons seek to the severity layout and the settled citation selection. WebVTT times include the chapter start and audio lead-in. [Display captions](narration/caption-cues.json) · [Chart cues](narration/chart-cues.json) · [Timeline](sequence.js) · [Dot chart](paper-dots.js)

To regenerate the desktop and mobile overview charts and the film figures for findings 56, 67 and 154, run `python3 src/film/export_figures.py` with the published HTML and MP4 in `media/`. It identifies each case by its finding ID and writes the settled chart to its existing file in `media/figures/`. Add `--finding 154` to export the settled astronomy figure alone. The [statistics](../../docs/cases/37.md) and [social science](../../docs/cases/54.md) case pages include their own figures.
