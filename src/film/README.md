# Rebuild the launch film

The renderer reads the public register, six supplied PCM narration clips, sentence timings and two supplied fonts. It produces a 1280 × 720 film at 24 frames per second with captions burned into the image, a separate WebVTT file and a Markdown transcript. The three featured finding IDs are 22, 18 and 37.

From the repository root, use a Python environment with NumPy and Pillow, and an FFmpeg executable with the libx264 and AAC encoders. The build is offline once these dependencies are available. The release verification used NumPy 2.3.5, Pillow 13.0.0 and FFmpeg 7.0.2 on Linux. Other library or encoder builds can produce different bytes.

```sh
mkdir film-output
python3 -B src/film/launch_film.py data/register.json src/film/narration film-output/launch.mp4
```

An FFmpeg executable on the command search path is sufficient. To select another copy, append `--ffmpeg path/to/ffmpeg`. Choose a new output folder to keep the published files intact. The Markdown and VTT outputs share the MP4 basename. To compare the resulting files, see the [published media digests](../../media/checksums.json).

The opening graphic counts distinct papers in the register. The case animations draw the published and recalculated values, and the final card identifies the repository. The voice inputs include the exact script and sentence timings used in this cut. [Narration credits](narration/CREDIT.md) · [Project and font notices](../../NOTICES.md)
