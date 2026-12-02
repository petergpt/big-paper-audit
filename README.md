# Big Paper Audit

**We audited 1,000 papers with GPT-6.2 Astra and Sol for an estimated $7,000.** We found at least one error in 855 papers, counting minor ones. Of those, 446 had a material or critical error. In 97, an error undermined a main conclusion.

[Read Big Paper Audit (PDF)](paper/big-paper-audit.pdf) · [Download the illustrated paper (HTML)](https://raw.githubusercontent.com/petergpt/big-paper-audit/main/paper/index.html) · [Watch the film](media/launch.mp4) · [Download the offline HTML player](https://raw.githubusercontent.com/petergpt/big-paper-audit/main/media/launch.html) · [Read the transcript](media/transcript.md) · [Download captions](media/launch.vtt)

<picture>
  <source media="(max-width: 600px)" srcset="media/figures/audit-overview-mobile.svg">
  <img src="media/figures/audit-overview.svg" alt="Of 1,000 audited papers, 855 had an error of any severity, 446 had a material or critical error, and 97 had an error that undermined a main conclusion.">
</picture>

## Run your own audit

Give your agent the illustrated paper and a DOI or file, then ask them to follow this instruction.

> Use the Big Paper Audit procedure on this paper. Map its central claims. Pick one that matters and save what would change your mind before testing. Show the source, calculation and what remains open. Mark proposed findings pending independent review.

[Audit a paper or model claim](docs/run-an-audit.md) · [Find papers in a field](docs/find-papers.md) · [Compare two auditing agents](docs/compare-auditing-agents.md)

## Five findings from the film

| Paper | Field | Citations | What the audit found |
| --- | --- | ---: | --- |
| [Gelfand & Smith](docs/cases/37.md) | Statistics | 7,968 | The target was 5%. The paper reported 15% for one sampling method. Its own formula gives 4.99%. At equal sampling cost, the method ranks first in this test. |
| [Comin & Hobijn](docs/cases/56.md) | Economics | 904 | The paper attributed at least 25% of the income gap between countries to delays in adopting technology. Its graph and spreadsheet put the share at about 15.5%. |
| [Fehr & Gächter](docs/cases/54.md) | Social science | 6,554 | The paper said above-average contributors punished below-average contributors in 74% of cases. The records give 58%. The broader count included people on the same side of the average. |
| [Davies et al.](docs/cases/67.md) | Materials science | 225 | The search counted some four-ion combinations several times. Its 32.38 billion passing entries represent 5.66 billion distinct combinations. |
| [Teachey & Kipping](docs/cases/154.md) | Astronomy | 217 | One table entry gave an evidence ratio of 7,369 to 1 for a moon. That value matches an earlier fit. The final fit still favours the moon, at 27 to 1. |

Citation counts are from OpenAlex on 28 November 2026.

## Explore the audit

We found 3,348 publication errors in 855 papers. Of these, 873 were material or critical, affecting 446 papers. [Reproduce the counts](docs/paper-counts.sql) · [Read the methods](docs/methods.md) · [Cost breakdown](docs/review-cost.md)

[Download the interactive field guide](https://raw.githubusercontent.com/petergpt/big-paper-audit/main/guide/index.html) · [Open the findings browser offline](docs/offline.md) · [Find the original sources](docs/sources.md) · [Download the public register](data/register.json) · [Read the data dictionary](docs/data-dictionary.md)

[Edition and file digests](data/edition.json) · [Rebuild the film](src/film/README.md) · [Licenses and credits](NOTICES.md)
