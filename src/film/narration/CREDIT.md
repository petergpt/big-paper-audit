# Narration credit

Synthetic narration with Piper’s Scottish female voice `en_GB-alba-medium`, based on the *Alba speech corpus* by Cassia Valentini-Botinhao and Junichi Yamagishi (University of Edinburgh, 2019). The corpus is licensed under Creative Commons Attribution 4.0 International. [Corpus](https://doi.org/10.7488/ds/2506) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

The selected Piper weights were fine-tuned from the medium US English Lessac base. Model revision `b4e358ffcb232591bf73a540e70f7de528e4174a`, ONNX SHA-256 `401369c4a81d09fdd86c32c5c864440811dbdcc66466cde2d64f7133a66ad03b`. [Pinned model card](https://huggingface.co/rhasspy/piper-voices/blob/b4e358ffcb232591bf73a540e70f7de528e4174a/en/en_GB/alba/medium/MODEL_CARD)

The v26 film reuses the v25 opening recording and the final invitation to explore the audit. Piper 1.4.2 generated the five case recordings and the closing chart narration with the same Alba voice. The noise scale is 0.60, noise width 0.68 and volume 0.85. Audio format is 22,050 Hz, 16-bit mono PCM. Scene times in `timings.json` use a continuous timeline with the WAVs placed end to end. Sentence cues are relative to the start of each WAV.

The narration script gives the words for each scene. The timing file pairs each scene with its WAV file and gives its sentence timings. The [edited caption cues](caption-cues.json) give the phrase boundaries used for the on-screen subtitles and [WebVTT file](../../../media/launch.vtt), which includes the film’s scene lead-ins and pauses. [Narration script](script.json) · [Timing file](timings.json)

In [opening-sync.json](opening-sync.json), each cue’s `text` is the stable key used by the animation. Its `basis` identifies the spoken phrase, and its `sample` is the onset in the opening WAV.

The [case word timings](case-words.json) give the individual word offsets in the five case recordings. The [closing word timings](closing-sync.json) give the sample offsets for the citation chart and the final invitation, relative to the beginning of the closing WAV.
