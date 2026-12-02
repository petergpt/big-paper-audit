# Big Paper Audit

**We audited 1,000 papers, checking about 14 claims per paper. In 97 papers, a material or critical error weakened or overturned a main claim.**

Across all grades, we found 3,348 errors in 855 papers. Of those errors, 873 were material or critical. They appeared in 446 papers, nearly half the papers we audited.

[Watch the film](media/launch.mp4) · [Download the offline HTML player](https://raw.githubusercontent.com/petergpt/big-paper-audit/main/media/launch.html) · [Read the transcript](media/transcript.md) · [Download captions](media/launch.vtt)

[Reproduce the counts](docs/paper-counts.sql) · [Read the methods](docs/methods.md)

## Five examples

| Finding | What the check found |
| --- | --- |
| [#500 · Ecology](docs/cases/500.md) | The paper says sheep outweigh all wild mammals. Its own tables put sheep at 38.9 million tonnes and wild land and marine mammals together at 61.4 million tonnes. |
| [#22 · Economics](docs/cases/22.md) | In a worked example, a new price benchmark in one country moved another country’s earlier measured growth from 0% to 19.98%, even though its own accounts stayed fixed. |
| [#164 · Social science](docs/cases/164.md) | The authors projected that the Chinese government fabricated about 448 million social media posts nationwide in 2013. Using one estimate of Jiangxi’s internet users throughout their model lowers the projection to about 328 million. |
| [#67 · Materials science](docs/cases/67.md) | A computer search counted 32.38 billion entries. Counting each combination of four ions and their proportions once gave 5.66 billion candidates. |
| [#154 · Astronomy](docs/cases/154.md) | In one analysis of Kepler-1625b, the published table favored a model with a moon over a planet-only model by about 7,369 to 1. The archived results gave about 27 to 1. |

## Explore the audit

[Open the findings browser offline](docs/offline.md) · [Find the original sources](docs/sources.md) · [Download the public register](data/register.json) · [Read the data dictionary](docs/data-dictionary.md)

[Edition and file digests](data/edition.json) · [Rebuild the film](src/film/README.md) · [Licenses and credits](NOTICES.md)
