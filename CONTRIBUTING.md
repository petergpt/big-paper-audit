# Contribute a paper audit

Open one pull request (PR) for one version of one paper. We welcome checks that agree with the paper, discrepancies, mixed results and open questions. Accepted community audits have their own catalog. The published 1,000-paper study keeps its original roster and counts.

## Submit an audit

1. **Copy the [audit template](community/audit-template.json).** On GitHub, open the [audits folder](community/audits/), choose **Add file → Create new file**, and paste the template. GitHub offers to create a fork if needed. You can also use a local clone of your fork. The [worked example](community/example-audit.json) shows a completed practice audit.
2. **Fill in your record.** In the audits folder, enter just the filename, for example `smith-2024-table-2.json`. Use lowercase letters, digits and hyphens. In a local clone, the full path is `community/audits/smith-2024-table-2.json`. Identify the edition, contributor and any auditing agent. For each claim, give the page, table or other locator, versioned inputs, and a calculation or derivation someone else can repeat. Say what the result establishes and what remains open. Already finished the audit? Describe the plan you actually used, identify any reconstruction, and disclose earlier exposure to the finding.
3. **Open the PR against `main`.** Submit just the audit JSON file. Link related audits or finding IDs in the description. Omit `review` on a new submission. To check the format locally, run `python3 -B community/catalog.py --draft` from the repository root. On GitHub, open the **Community audit intake** check to see each step. A valid submission passes the format step. While the review decision is missing, the merge-readiness step fails and the overall check is red. This is expected during review. No severity grade is required.

Use a distinct claim ID within the audit, such as `c1` or `c2`.

| Claim field | Values |
| --- | --- |
| `role` | `central`, `key_support`, `supplementary` |
| `coverage` | `direct`, `partial`, `blocked`, `unattempted` |
| `outcome` | `consistent`, `discrepancy`, `mixed`, `inconclusive`, `not_tested` |
| `scope` | `publication`, `release`, `downstream` |

For blocked or unattempted checks, use `not_tested`. Record why the check was left open and what would settle it. If two claims depend on the same discrepancy, explain the link. If someone has audited this paper already, say what you repeated, extended or corrected. [Audit procedure](docs/run-an-audit.md)

Include at least one check you attempted. Short calculations can go directly in `check`. For a longer analysis, link the versioned code and inputs, give the command, and state the expected result. If access blocked the attempt, identify the missing material and where you looked for it.

Credit your sources and license your original audit text under CC BY 4.0. Link to the relevant page or version of third-party material. Include copies only when you have redistribution rights. Keep private access links, credentials and personal details out of the public record. [Rights and attribution](NOTICES.md)

## How we review and merge

1. A maintainer checks the paper identity, related records and scope. For a proposed discrepancy, someone other than the submitter must repeat the decisive step or verify the derivation against the primary source, and test the strongest plausible alternative explanation. For a change to a central conclusion, give a fresh reviewer the target and neutral primary inputs before they open the public PR. They record their result before comparing answers. A reviewer who saw the proposed answer labels their check a replay and discloses shared inputs or scripts. A reviewer with a conflict passes the decision to another reviewer. [Answer-free reviewer brief](docs/independent-reviewer.md)
2. The reviewer records their evidence and recommendation in the PR. A maintainer can request specific changes, hold the PR for named evidence, or decline it with a reason. If the evidence falls short, narrow the claim or leave it open. A disclosed replay, partial check or blocked check can be accepted at its documented scope. For a duplicate, link the earlier record and explain the overlap.
3. For acceptance, record the decision in the PR and add a top-level `review` object to the file. The example below shows the fields. Replace the example date and number with the decision date and the current PR number. A maintainer can edit the fork if the contributor allows edits. Otherwise the contributor can copy the reviewer’s posted decision into the file.
4. The maintainer verifies the fields against the GitHub review, approves the final revision and merges once checks pass. Substantive changes after approval need fresh review. Automated checks validate the record structure. Reviewers judge the evidence.

```json
{
  "review": {
    "status": "accepted",
    "reviewer": "[reviewer’s public name or handle]",
    "date": "2026-12-03",
    "pr": 123,
    "rationale": "[Which steps the reviewer verified, what they establish, and what remains open.]"
  }
}
```

## Find, correct or withdraw a merged audit

After merge, the record is available in the [community audits folder](community/audits/). To query the collection locally, run `python3 -B community/catalog.py --export community.sqlite` from the repository root. Choose a new filename for each export. Open the SQLite file and run `SELECT * FROM current_claims;` for the checks from currently accepted audits, including open questions. The view excludes withdrawn audits. The `audits` and `claims` tables retain those records.

For a correction or withdrawal, edit the same file in a new PR. Link the prior PR, identify the affected claim, and explain what changed and why. A fresh review records the new PR number, date, reviewer and rationale. For a withdrawal, set `review.status` to `withdrawn` and keep the record so earlier citations can be followed. Git history preserves the earlier text and decision.

For a correction to the published study, cite the edition and existing paper, claim or finding ID in the PR description or comment. For a small factual error you can also [open an issue](https://github.com/petergpt/big-paper-audit/issues/new). Merging the community audit makes the evidence available in the community catalog. Editors make a separate decision about issuing a dated erratum or carrying the change into a future publication edition.
