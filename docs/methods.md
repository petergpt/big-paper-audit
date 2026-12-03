# How to read the unified audit

To apply the method to another paper or compare auditing agents, use the [guide for a new audit](run-an-audit.md).

The public launch edition derives from the unified audit. The [edition record](../data/edition.json) identifies the upstream register and the sanitized public copy.

The original audit used GPT-6.2 Sol and GPT-6.2 Astra. GPT-6.2 Astra then independently reviewed the fixed roster of 1,000 influential papers across nine fields using the Ultra reasoning setting. The reviewers submitted their paper records before the comparison with the earlier findings. The register’s finding counts are **editorially accepted findings**. After Astra's paper records were locked, the editors accepted its proposed findings by default at the scope of the recorded evidence. They retained earlier findings on issues Astra had not addressed and counted repeated accounts of the same defect in the same object once. Explicit holds remain ungraded.

Only specific documented disagreements that could change a finding, its attribution or the reach of a test were checked during the merge. The editors did not repeat the 1,000-paper audit or independently confirm every finding. A record can describe an independent check when the evidence identifies the exact proposition tested, the source used and what the check found.

At standard API prices, the recorded Sol and Astra reviews and follow-up checks would cost $6,986 across 1,000 papers, or $6.99 per paper. [Audit cost and token counts](review-cost.md)

## How we counted papers

We counted **3,348 publication errors** by counting each accepted finding ID once where `scopeType = 'publication'`. Of these findings, **873 were serious**, meaning material (grades 5–7) or critical (grades 8–10). Grades 1–4 are local. The grade describes the consequence for the specified object.

The paper counts below are nested. Each row selects a subset of the papers in the row above it, and a paper counts once per row regardless of how many findings qualify. A main claim is one the audit mapped as `central`. To identify the 97 papers, we joined each publication finding to its linked claims on the same paper. A paper qualified when at least one grade 5–10 finding linked to a central claim had an impact of `weakened` or `overturned`. [Counting query](paper-counts.sql) · [Register definitions](data-dictionary.md)

| Criterion | Papers out of 1,000 |
| --- | ---: |
| At least one error in the publication, including minor errors | 855 |
| At least one such finding graded material or critical | 446 |
| At least one such material or critical finding weakened or overturned a main claim | 97 |
| At least one such material or critical finding overturned a main claim | 46 |

Of the 1,000 audited papers, 180 had at least 10,000 citations in the November 2026 OpenAlex snapshot. Of those 180 papers, 78 had at least one material or critical error in the publication itself. Those 78 are included in the 446 above. [Reproduce the citation count](paper-counts.sql)

Including findings on a release or downstream use gives 3,764 findings across 882 papers. Another 611 cases remain ungraded holds. Prior disclosure is recorded separately.

## How we counted discrepancies

Of 14,541 mapped claims, 6,704 received a direct check, 7,704 a partial check and 133 were blocked. That gives 14,408 checked claims across the 1,000 papers, an average of 14.408 per paper. Of those checked claims, 1,531 (10.6%) had a `discrepancy` outcome. They came from 681 distinct papers. The SQL counts claim records and distinct paper IDs separately. [Counting queries](paper-counts.sql) · [SQLite instructions](offline.md#count-checked-claims-and-papers)

A discrepancy records the outcome of a check on a claim. A finding records an accepted error, its scope and its grade. A finding can link to several claims, so there is no one-to-one correspondence between the 1,531 claim records and the publication findings. Of the 97 papers with a material or critical finding that weakened or overturned a main claim, 88 had at least one claim with a discrepancy outcome.

Of the other checked claims, 9,508 agreed within the scope tested, 2,602 had mixed results and 767 were inconclusive. A claim’s check can reach only part of what the paper says. The data dictionary defines each outcome and its display group. [Claim outcome codes](data-dictionary.md#claims)

Claim coverage describes the evidence for a proposition. A direct check decides it at the stated scope. A partial check reaches one component and leaves an identified question open. A blocked check records the missing input. Reading a whole paper measures reading depth. Complete central coverage requires direct checks of every mapped central claim. Field totals describe the selected papers, the evidence available and the checks performed. The roster was selected for influence and test opportunities, so these totals cannot estimate the prevalence of errors across the literature.

## Decisions that affect interpretation

- **Which edition carries the error?** In the CoRE MOF paper, the accepted manuscript gives 346 remaining structures. The final journal conclusion on p. 6191 gives 345, in agreement with Table S10 and the inventory of 5,109 structures less 4,764 released. The register counts the typo once against the manuscript. [Accepted manuscript](https://www.osti.gov/servlets/purl/1477221) · [Journal article](https://doi.org/10.1021/cm502594j)
- **Which inputs determine the number?** For global fishing catches after excluding quota countries, the 1996–2010 slope is −0.86435 Mt/year including discards and −0.56449 excluding them. Figure 2 labels the latter series, but its printed curves differ from the deposited workbook. The source of the prose value of −1.01 remains unresolved. In the same supplement the paired catches and per-person values imply incompatible populations. An earlier catch series could account for that discrepancy, so the evidence cannot identify a replacement denominator. [Article and supplement](https://doi.org/10.1038/ncomms10244) · [Preserved workbooks](https://doi.org/10.5683/SP2/WKSF1Q)
- **Which claim did the test decide?** In the cascade model, a counterexample directly establishes an error in the equation for the triggering probability of a seed of given degree. Deciding whether the most connected initiator is especially influential in sparse versus dense finite networks also requires the realized maximum degree and the cascade outcomes in each regime. That broader comparison has partial coverage. [Watts, p. 5771](https://pmc.ncbi.nlm.nih.gov/articles/PMC122850/)
- **Which population does a recalculation describe?** In the breast-cancer validation study, requiring controls to remain disease-free through their last visit after at least five years reproduces all eight Table 2 cells and the node-negative odds ratio of 15.30. Using disease status at five years gives 12.42 in a different eligible population. Both estimates support the association. The intended eligibility rule remains uncertain. [Study, Table 2](https://doi.org/10.1056/NEJMoa021967)

## Earlier reviews and statistics

The original roster combined 246 papers from earlier rounds, including known-error calibration cases, with 754 expansion papers. The earlier release's claim mapping and review procedures produced its own statistics, including 6,764 mapped claims and 331 papers with direct checks of all mapped central claims. Those figures describe that historical edition.

During the December discovery handoff, a separate QA exercise checked particular propositions in 18 papers, two per field, drawn from the 389 records then available. That exercise identified several of the scope problems above. It supplies evidence for the named decisions. Its sampling frame and within-paper checks cannot estimate the error rate of the unified register.
