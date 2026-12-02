# Big Paper Audit

**We audited 1,000 papers with GPT-6.2 Astra and Sol for an estimated $7,000.** We found errors in about 85% of the papers. Nearly half had a serious error. In 97 papers, an error undermined a main conclusion.

[Read Big Paper Audit (PDF)](paper/big-paper-audit.pdf) · [Download the illustrated paper (HTML)](https://raw.githubusercontent.com/petergpt/big-paper-audit/main/paper/index.html) · [Watch the film](media/launch.mp4) · [Download the offline HTML player](https://raw.githubusercontent.com/petergpt/big-paper-audit/main/media/launch.html) · [Read the transcript](media/transcript.md) · [Download captions](media/launch.vtt)

![Of 1,000 audited papers, 855 had an error, 446 had a serious error, and 97 had an error that undermined a main conclusion.](media/figures/audit-overview.svg)

## Run your own audit

Give your agent the illustrated paper and a DOI or file, then ask them to follow this instruction.

> Use the Big Paper Audit procedure on this paper. Map its central claims. Pick one that matters and save what would change your mind before testing. Show the source, calculation and what remains open. Mark proposed findings pending independent review.

[Audit a paper or model claim](docs/run-an-audit.md) · [Find papers in a field](docs/find-papers.md) · [Compare two auditing agents](docs/compare-auditing-agents.md)

## Five examples

| Finding | Citations | What went wrong |
| --- | ---: | --- |
| [#500 · Ecology](docs/cases/500.md) | 294 | Sheep outweigh wild mammals on land. Adding the marine mammals in the paper’s tables puts wild mammals at 61.44 million tonnes and sheep at 38.9 million. |
| [#22 · Economics](docs/cases/22.md) | 6,394 | In a three-country test, a new survey revised earlier reference prices. Another country’s measured growth rose from 0% to 19.98% while its own accounts and benchmarks stayed fixed. |
| [#164 · Social science](docs/cases/164.md) | 1,293 | The calculation used two different internet-user counts for Jiangxi province. Using one count consistently cuts the national projection from 448 million to 328 million fabricated posts a year. |
| [#67 · Materials science](docs/cases/67.md) | 225 | The code counted the same four ions in the same proportions again under different sets of elements. Its 32.38 billion passing entries represent 5.66 billion distinct combinations. |
| [#154 · Astronomy](docs/cases/154.md) | 217 | One value in the paper’s table matches an earlier model fit. The table gives the moon model an evidence ratio of 7,369 to 1. The final fit gives 27 to 1 for the same comparison. |

Citation counts are from OpenAlex on 28 November 2026.

## Explore the audit

We found 3,348 publication errors in 855 papers. Of these, 873 were material or critical, affecting 446 papers. [Reproduce the counts](docs/paper-counts.sql) · [Read the methods](docs/methods.md) · [Cost breakdown](docs/review-cost.md)

[Download the interactive field guide](https://raw.githubusercontent.com/petergpt/big-paper-audit/main/guide/index.html) · [Open the findings browser offline](docs/offline.md) · [Find the original sources](docs/sources.md) · [Download the public register](data/register.json) · [Read the data dictionary](docs/data-dictionary.md)

[Edition and file digests](data/edition.json) · [Rebuild the film](src/film/README.md) · [Licenses and credits](NOTICES.md)
