# Big Paper Audit

**00:00:00 · The audit**
We audited a thousand papers with GPT-6.2 Astra and Sol. Eight hundred and fifty-five had at least a minor error. In ninety-seven, an error undermined a main conclusion.

**00:00:12 · The papers by citation count**
Each dot is one paper. Its colour shows the most serious error we found. Watch the same papers move into groups by citation count. Even among the most cited papers, we found serious errors. Here are two examples from the audit.

**00:00:30 · Economics**
Why are average incomes higher in some countries than in others? Two economists looked at when countries began using technologies like railways and telephones. They said later adoption explained at least a quarter of the income gap between countries. Yet their own spreadsheet gives fifteen and a half per cent of that gap. We repeated the calculation and got the same answer. Their model still links later adoption to lower incomes. The paper overstated how much of the gap that explains.

**00:00:59 · Materials science**
Chemists used a computer to look for possible new materials. They reported that more than ten billion combinations of four ions passed their tests. But their code could count the same four ions in the same proportions again on a different list. We kept their tests and counted each combination once. That left five point seven billion distinct candidates.

**00:01:21 · Explore the audit**
You can explore the papers and check our calculations in Big Paper Audit on GitHub.

https://github.com/petergpt/big-paper-audit

## Narration

Voice: en_GB-alba-medium

# Narration credit

The voice in all five scenes is AI-generated. Piper’s Scottish English Alba voice reads the narration.

Alba is based on the *Alba speech corpus* by Cassia Valentini-Botinhao and Junichi Yamagishi (University of Edinburgh, 2019), licensed under Creative Commons Attribution 4.0 International. [Corpus](https://doi.org/10.7488/ds/2506) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

Piper 1.4.2 synthesized the recordings with the model `en_GB-alba-medium`, fine-tuned from the medium US English Lessac base. The WAV files contain 22,050 Hz, 16-bit mono PCM. Caption times refer to the audio in each scene’s WAV file and use its own synthesis timings. [Pinned model card](https://huggingface.co/rhasspy/piper-voices/blob/b4e358ffcb232591bf73a540e70f7de528e4174a/en/en_GB/alba/medium/MODEL_CARD)
