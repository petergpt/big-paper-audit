# Rebuild the launch film

The v15 cut uses seven narration clips. In order, they cover the introduction, ecology [#500](../../docs/cases/500.md), economics [#22](../../docs/cases/22.md), social science [#164](../../docs/cases/164.md), materials science [#67](../../docs/cases/67.md), astronomy [#154](../../docs/cases/154.md), and closing. [Case sources](../../docs/sources.md) · [Public register](../../data/register.json)

To rebuild v15 offline, use the matching renderer, seven narration WAVs, script, sentence timings, edited caption cues, fonts and the six [illustrations](film-assets/v15/ART.md). From the repository root, run the renderer with Python 3.11 or later, Pillow and FFmpeg with the libx264 and AAC encoders.

```sh
mkdir -p film-output
python3 -B src/film/launch_film.py data/register.json src/film/narration film-output/big-paper-audit-launch-v15.mp4
```

The renderer also writes `big-paper-audit-launch-v15.md` (transcript) and `big-paper-audit-launch-v15.vtt` (captions) in the output directory. To use an FFmpeg executable outside your search path, append `--ffmpeg path/to/ffmpeg`. Encoded bytes can vary with library and encoder versions. [Published media digests](../../media/checksums.json)

[Narration script](narration/script.json) · [Sentence timings](narration/timings.json) · [Caption phrases and timing](narration/caption-cues.json) · [Opening animation timing](narration/opening-sync.json) · [Narration credits](narration/CREDIT.md) · [Font licenses and project notices](../../NOTICES.md)
