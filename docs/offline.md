# Open the findings browser offline

1. On the repository page choose **Code → Download ZIP**, or clone the repository with Git.
2. Extract the ZIP. In the extracted folder, double-click **browser/index.html**. A current browser with JavaScript enabled will display the index. GitHub’s HTML file view shows the source code.
3. Select **Findings**, **Papers**, **Claims** or **Holds**. Search by title, DOI, text or record ID. Open a row for the reported claim, evidence, scope and source links. Bookmark the address to return to that record in the same copy.

The index embeds all four collections and works as a single file. External publications and data archives need an internet connection. The launch film and its burned-in captions play locally from the media folder. A separate VTT and transcript are included.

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

The result is 3,348 findings on 855 papers. Removing the scope condition gives 3,764 findings linked to 882 papers. The 611 ungraded holds have their own table.

[Register fields](data-dictionary.md) · [Methods and scope](methods.md) · [Edition and digests](../data/edition.json)

[paper-counts.sql](paper-counts.sql) reproduces the four nested README totals from the SQLite export. It joins each finding to every linked claim on the same paper and counts each paper only once in each column.
