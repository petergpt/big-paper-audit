# Reviewed community audits

Each JSON file in this directory records one community audit of one paper version, with its claim checks and editorial decision. The filename supplies the audit ID. The catalog starts empty and grows as maintainers merge reviewed submissions. The original 1,000-paper edition has its own [public register](../../data/register.json).

To submit your work, follow the [contribution guide](../../CONTRIBUTING.md). You can copy the [blank audit record](../audit-template.json) or consult the [worked practice example](../example-audit.json).

To query the merged records, run `python3 -B community/catalog.py --export community.sqlite` from the repository root. The `audits` table includes each editorial decision and its PR number. The `current_claims` view includes claim checks from currently accepted audits. For example, count checks by coverage and outcome with this query.

```sql
SELECT coverage, outcome, COUNT(*) AS checks
FROM current_claims
GROUP BY coverage, outcome
ORDER BY coverage, outcome;
```

When reporting totals, distinguish papers, audits and claim checks. Several audits can cover the same paper. These voluntary submissions describe the papers and claims contributors chose to examine.
