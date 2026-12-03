# Open the findings browser offline

1. On the repository page choose **Code → Download ZIP**, or clone the repository with Git.
2. Extract the ZIP. In the extracted folder, double-click **browser/index.html**. A current browser with JavaScript enabled will display the index. GitHub’s HTML file view shows the source code.
3. Select **Findings**, **Papers**, **Claims** or **Holds**. Search by title, DOI, text or record ID. Open a row for the reported claim, evidence, scope and source links. Bookmark the address to return to that record in the same copy.

The index embeds all four collections and works as a single file. External publications and data archives need an internet connection.

Open the [interactive field guide](../guide/index.html) to watch the film in six chapters. The opening chapters count errors across the full roster and then among its 180 papers with at least 10,000 citations. Three illustrated checks follow. How much of the income gap between countries did delays in adopting technology explain? How many distinct combinations of four ions passed a materials search? How strongly did telescope measurements favour a moon orbiting a distant planet? The guide also includes two additional case records and interactive charts. For deeper reading, the [print paper](../paper/big-paper-audit.pdf) illustrates all five examples. The [illustrated paper](../paper/index.html) is also available in HTML. The media folder contains the film, standalone player, case figures, captions and transcript.

Open [the illustrated README](../readme/index.html) in a browser after extraction. The file includes the complete film, English captions, transcript, typeface and charts. The film plays when you press **Play**.

## Reproduce the public results

From the extracted repository root, use Python 3.11 or later with its standard SQLite module. No packages or downloads are required.

```sh
python3 -B reproduce.py
python3 -B reproduce.py --export ../audit-tables
python3 -B examples/500/check.py
```

The first command recomputes paper and finding counts, checks identifiers and relationships, verifies the public register digest and rebuilds the offline index for byte comparison. The second writes an identical index, four JSONL tables and a checked SQLite database to a new directory. The third verifies the four author tables supplied for the wild-mammal case and repeats the biomass comparison.

To count papers with a finding on the publication itself, run this query in the exported database. A paper can have several findings.

```sql
SELECT COUNT(*) AS findings, COUNT(DISTINCT paperId) AS papers
FROM findings
WHERE scopeType = 'publication';
```

The result is 3,348 findings across 855 papers with at least a minor error in the publication itself. Removing the scope condition gives 3,764 findings linked to 882 papers. The 611 ungraded holds have their own table.

The published query joins each finding to its claims and counts each paper once for each criterion, including the 97 with a material or critical publication finding that weakened or overturned a main claim. [Paper-count query](paper-counts.sql) · [Paper criteria and results](methods.md#how-we-counted-papers)

## Count checked claims and papers

Run the second query in the [counting SQL file](paper-counts.sql) against the exported SQLite database. Each row in `claims` represents one claim on one paper. The query counts both rows and distinct paper IDs.

The result is 14,408 checked claims across 1,000 papers, with 1,531 discrepancy outcomes across 681 of those papers. [Register fields](data-dictionary.md) · [Methods and scope](methods.md) · [Edition and digests](../data/edition.json)

## Count highly cited papers

Run the third query in the [counting SQL file](paper-counts.sql) against the same database. The citation threshold selects 180 papers from the November 2026 OpenAlex snapshot. Of those, 78 had at least one material or critical publication error. A paper with several qualifying findings counts once.

## Rebuild the README charts

From the repository root, run `python3 -B src/figures/build.py`. It reads `data/register.json` and writes desktop and mobile SVGs for individual publication years and decades, research field, claim coverage, finding type and severity by citation band to `media/figures/`.

## Rebuild the illustrated README

After updating the film, captions or charts, run these commands from the repository root. The preview exporter uses FFmpeg. The page builder uses Python with `beautifulsoup4` and `markdown-it-py`.

```sh
python3 -B src/film/export_readme_preview.py
python3 -B src/illustrated_readme/build.py --root . --output readme/index.html
```
