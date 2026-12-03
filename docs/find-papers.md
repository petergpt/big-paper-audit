# Find papers for an audit

Choose the papers before anyone tests for errors. The landmark route below finds work whose results, data or methods other people use. Its yield describes the selected roster. Estimating error prevalence in a literature would require a defined population and a probability sample.

## Give this to an agent

> Find [number] papers in [field and years] using the two search routes below. Before searching, write down the selection rules, cutoff date, allocations and reserves. Return the queries, dated candidate ledger, ranked roster, and a source locator for each claim and documented use. Keep exclusions and access failures. Stop at selection and give the frozen roster to the audit team.

## 1. Declare the search

Specify fields or subfields and the taxonomy version, year bands, eligible publication types, and slots per group. Allow relevant proceedings and older work. Set the candidate depth, tie-break and reserve policy in advance. Our standard uses up to 20 eligible bibliometric candidates per subfield, year band and type. A smaller search is workable if the saved plan says how deep it goes. Keep known-error calibration cases in a separately labeled set.

## 2. Search through citations and through use

- **Bibliometric route.** Retrieve a dated ranking from a citation index such as OpenAlex. Save the query, index or snapshot, filters, ordering, timestamp, candidate IDs and scores. Use a citation percentile normalized for field, year and type when available. Record missing values, including incomplete citation windows.
- **Documented-use route.** Choose two to four independent starting sources per subfield before screening, such as an assessment, standard or benchmark. Follow citations one step from the passage where a method, number or dataset is actually used. Save the downstream source, locator, team and what they did with the contribution. Say whether changing the specific result would change anything for that user. Following this route can recover work missed by the index.

Resolve alternate identifiers to one paper ID, preserve the exact edition, and retain both nomination routes when they converge. Have another reader verify the passages supporting landmark status. Record shared data, investigators or decision processes that bear on independence.

| Influence tier | Evidence needed before testing |
| --- | --- |
| A · Field landmark | Two independent substantive uses with uptake across subfields, or adoption in a field-wide assessment, benchmark or standard plus an independent substantive use. |
| B · Subfield landmark | Two independent substantive uses in a defined subfield. Identify what the users would revisit. |
| C · Influential candidate | Citation prominence, one documented use, or a strong nomination with adoption still to establish. Include these as comparisons if the allocation calls for them. |

## 3. Freeze the list and check access

Within each group rank A before B, then by descending frozen percentile, then by paper ID. Within a tier place missing percentiles last. Save a dated roster and the complete candidate ledger before running tests. Record subsequent changes separately.

For each target give the claim locator, a test that could change the answer, and the input it requires. Inspect the actual file, version and relevant contents before marking it ready. Record access as open, controlled, unavailable or unverified. If a discovery cohort allows reserves, draw the next eligible candidate in the same frozen group and retain both decisions. A fixed-roster replication keeps every original slot.

## Record the selection decision

**Fictional example.** Two downstream groups used the same released reference series to normalize measurements in one subfield. The first group's Methods §2 identifies the series and the second group's Appendix A identifies its release. The journal paper qualifies as B. Its Table 3 claims the revised series changes a trend. The revision workbook is unavailable. The row keeps its B rating and original rank, names the missing workbook, and records whether a reserve was used. Another reader can now recover that test without repeating the nomination.

Use one row per candidate, with linked rows for its downstream sources if needed.

```csv
paper_id,edition,field,year_band,type,route,query_or_seed_id,search_date,rank,percentile,use_sources_and_locators,tier,claim_and_locator,required_input,access,decision_and_reason,reserve_for
```

Hand off the frozen paper IDs, editions and primary-source links. Keep expected outcomes or previous audit judgments out of blinded reviewers' packets. At reporting time show counts screened, eligible, selected, blocked and tested by field and era so readers can see what the search and the available evidence favored. [Run an audit](run-an-audit.md)
