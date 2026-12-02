# Big Paper Audit

**In 97 of the 1,000 audited papers, a material or critical error in the publication weakened or overturned a central claim. In 46 of those papers, a central claim was overturned.** Nearly half the roster (446 papers) had a material or critical publication error. Across all grades, 855 papers had at least one publication error.

[Watch the launch film](media/launch.mp4) · [Read the transcript](media/transcript.md) · [Download captions](media/launch.vtt) · [Open the findings browser offline](docs/offline.md) · [Explore the sources](docs/sources.md)

## How far did the errors reach?

| Papers out of 1,000 | Narrower outcome within the preceding row |
| ---: | --- |
| **855** | At least one accepted finding on the publication itself |
| **446** | At least one material or critical publication finding (grade 5–10) |
| **97** | At least one such finding weakened or overturned a linked **central claim** |
| **46** | At least one such finding overturned a linked **central claim** |

Each row counts distinct papers. A central claim is a proposition the audit classified as central to that paper. A paper can retain other central claims after one is overturned. [Reproduce the four counts](docs/paper-counts.sql)

## Three findings in the film

| Paper | What changed |
| --- | --- |
| [Penn World Table](docs/cases/22.md) | With one country’s own accounts fixed, a new benchmark elsewhere moved its earlier measured growth from 0% to 19.98% in a constructed example. |
| [Stability selection](docs/cases/18.md) | At the theorem’s minimum penalty, one irrelevant variable entered about 7.6% of the time in an example with a total failure allowance of five per billion. |
| [Sampling-based marginal densities](docs/cases/37.md) | Applying the printed weights reversed the benchmark ranking. At the same random-draw budget, importance sampling had the smallest error of the three methods. |

All three findings were graded critical (8–9). The papers had between 3,394 and 7,968 citations in the audit’s November 2026 OpenAlex snapshot.

## What the audit covered

The editors accepted 3,348 publication findings. Including findings on associated releases and downstream uses brings the total to 3,764 findings across 882 papers.

The roster spans nine fields and was selected for influence and opportunities to test claims. The counts describe these papers. The review mapped 14,541 claims, checked 14,408 directly or in part, and recorded a discrepancy on 1,531 checked claims. Mixed outcomes are counted separately. Another 611 cases remain ungraded holds. [Read the methods and limitations](docs/methods.md)

## Work with the data

[Sanitized public register](data/register.json) · [Edition, counts and SHA-256 digests](data/edition.json) · [Data dictionary](docs/data-dictionary.md) · [Reproduce the counts and export SQLite or JSONL](docs/offline.md) · [Rebuild the film](src/film/README.md) · [Licenses and credits](NOTICES.md)
