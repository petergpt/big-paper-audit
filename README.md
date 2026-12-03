<h1>
  <a href="https://petergpt.github.io/big-paper-audit/" title="Big Paper Audit">
    <picture>
      <source media="(max-width: 650px)" srcset="media/readme/paper-cover-mobile.png">
      <img src="media/readme/paper-cover.png" width="100%" alt="Read Big Paper Audit. Of 1,000 papers audited, 855 had at least a minor publication error, 446 had a material or critical error, and 97 had an error that undermined a main conclusion.">
    </picture>
  </a>
</h1>

**We audited 1,000 papers with GPT-6.2 Astra and Sol for an estimated $7,000.** 855 had at least a minor error in the publication itself. Of those, 446 had a material or critical error. In 97, an error undermined a main conclusion. In 46 of those 97 papers, at least one central claim was overturned.

[Read the illustrated paper online](https://petergpt.github.io/big-paper-audit/) · [Download the PDF](paper/big-paper-audit.pdf) · [Watch the film](media/readme/science-reporter-one-take.mp4) · [Explore the charts](#the-audit-in-charts)

<!-- film-preview:start -->
<a href="media/readme/science-reporter-one-take.mp4">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="media/readme/film-poster.png">
    <img src="media/readme/film-preview.gif" alt="Animated excerpt from Big Paper Audit. Select to watch the full film with sound.">
  </picture>
</a>
<!-- film-preview:end -->

## Run your own audit

Give your agent the illustrated paper and a DOI or file, then ask them to follow this instruction.

> Use the Big Paper Audit procedure on this paper. Map its central claims. Pick one that matters and save what would change your mind before testing. Show the source, calculation and what remains open. Mark proposed findings pending independent review.

[Audit a paper or model claim](docs/run-an-audit.md) · [Find papers in a field](docs/find-papers.md) · [Compare two auditing agents](docs/compare-auditing-agents.md)

For an independent check, give a fresh reviewer the [answer-free reviewer brief](docs/independent-reviewer.md) and the source material. Ask them to record their result before sharing yours.

Already audited a paper? [Submit your audit for review](CONTRIBUTING.md). We welcome checks that reproduce a result, uncover a discrepancy, or document where the evidence runs out. Reviewed submissions go into the [community audit catalog](community/audits/README.md). The figures below describe the original 1,000 papers.

## The audit in charts

<picture>
  <source media="(max-width: 600px)" srcset="media/figures/audit-overview-mobile.svg">
  <img src="media/figures/audit-overview.svg" alt="Of 1,000 audited papers, 855 had at least a minor error in the publication itself, 446 had a material or critical error, and 97 had an error that undermined a main conclusion.">
</picture>

The overview counts papers with errors in the publication itself. The 855 include papers whose most serious publication error was minor. The charts use the same public register as the explorer. Start with the papers by decade and field, then follow their claims and findings. [Open the interactive field guide offline](docs/offline.md)

### Publication decade

<picture>
  <source media="(max-width: 760px)" srcset="media/figures/publication-years-mobile.svg">
  <img src="media/figures/publication-years.svg" alt="Audited papers by publication decade and highest finding severity. The largest cohorts are the 2010s with 305 papers and the 2000s with 207.">
</picture>

The papers span 1805–2025. The 2000s and 2010s contribute 512 of the 1,000 papers. Each paper appears once, grouped by its highest accepted finding across the publication, associated releases and downstream uses. Five early decades have only one paper each.

<details>
<summary>See every publication year, 1805–2025</summary>

<picture>
  <source media="(max-width: 760px)" srcset="media/figures/publication-by-year-mobile.svg">
  <img src="media/figures/publication-by-year.svg" alt="Annual counts for all 221 calendar years. The roster includes papers from 103 distinct years, with a peak of 44 papers published in 2020.">
</picture>

The roster contains papers from 103 distinct years. Counts measure the papers selected for this audit.

</details>

### Research field

<picture>
  <source media="(max-width: 760px)" srcset="media/figures/field-results-mobile.svg">
  <img src="media/figures/field-results.svg" alt="Papers with a serious publication finding out of all audited papers in each field. Counts range from 21 of 110 in medicine and health to 65 of 103 in statistics and mathematical methods.">
</picture>

How many papers in each field had a material or critical finding **in the publication itself**? The chart shows the count and denominator for each field. Selection and access to evidence varied across fields, so the percentages describe this roster.

### Claim coverage

<picture>
  <source media="(max-width: 760px)" srcset="media/figures/claim-coverage-mobile.svg">
  <img src="media/figures/claim-coverage.svg" alt="Direct, partial and blocked checks by claim role. Direct checks covered 40.3% of central claims, 51.9% of key supporting claims and 54.5% of supplementary claims.">
</picture>

Of 7,733 central claims, 3,113 received a direct check, 4,607 received a partial check, and 13 were blocked. A direct check decides the claim at its stated scope. A partial check reaches one component and leaves a specific question open.

### Types of findings

<picture>
  <source media="(max-width: 760px)" srcset="media/figures/finding-types-mobile.svg">
  <img src="media/figures/finding-types.svg" alt="Counts and shares for all seven types of findings. Reporting errors and overstated claims account for 72.1% of the 3,764 accepted findings.">
</picture>

The register contains 3,764 accepted findings across all three scopes. Reporting errors and overstated claims account for 2,714, followed by 438 calculation and code errors. A paper can contribute several findings.

### Severity and citations

<picture>
  <source media="(max-width: 760px)" srcset="media/figures/severity-citations-mobile.svg">
  <img src="media/figures/severity-citations.svg" alt="Finding counts by severity and the citation band of the affected paper. In the 10,000-plus citation band, there are 578 local, 171 material and 26 critical findings.">
</picture>

Of the 180 audited papers with at least 10,000 citations in the November 2026 OpenAlex snapshot, **78 had a material or critical error in the publication itself**. The chart counts individual findings across the publication, associated releases and downstream uses. Its 26 critical findings in this citation band belong to 16 papers. Multiple findings can belong to the same paper, and papers without a verified citation count have their own row.

## Three findings from the film

| Paper | Field | Citations | What the audit found |
| --- | --- | ---: | --- |
| [Comin & Hobijn](docs/cases/56.md) | Economics | 904 | The authors studied when countries adopted technologies such as railways and telephones. They attributed at least 25% of the gap in income per person to those delays. Their spreadsheet records a share of 15.5%. Repeating the calculation with their data confirms that estimate. |
| [Davies et al.](docs/cases/67.md) | Materials science | 225 | A search for possible new materials reported over 10 billion four-ion candidates. Its code could count the same four ions in the same proportions on several lists. Applying the same tests and counting each combination once gave 5.66 billion distinct candidates. |
| [Teachey & Kipping](docs/cases/154.md) | Astronomy | 217 | Astronomers compared a distant planet with a moon to a planet crossing its star alone, earlier or later than expected. The paper reported that the starlight measurements favoured the moon model by 7,369 to 1 in one test. That figure matches an earlier calculation. In the final calculation, the planet-alone model gained support. The moon model still led, at 27 to 1. |

## Additional case records

| Paper | Field | Citations | What the audit found |
| --- | --- | ---: | --- |
| [Gelfand & Smith](docs/cases/37.md) | Statistics | 7,968 | Two statisticians compared ways to estimate probabilities. The answer in one test was 5%. The paper reported 15% for a method it judged inaccurate. Its formula gives 4.99%, and the method ranks first at equal sampling cost. |
| [Fehr & Gächter](docs/cases/54.md) | Social science | 6,554 | In 74% of punishments, the punisher had given more to the pot than the recipient. Both could still be below average. The paper said 74% went from above the group average to below it. Only 58% did. |

Citation counts are from OpenAlex on 28 November 2026. For a closer look at all five examples, see the figures in the [print paper](paper/big-paper-audit.pdf).

## Explore the audit

We found 3,348 publication errors in 855 papers. Of these, 873 were material or critical, affecting 446 papers. [Reproduce the counts](docs/paper-counts.sql) · [Read the methods](docs/methods.md) · [Cost breakdown](docs/review-cost.md)

[Download the interactive field guide](https://raw.githubusercontent.com/petergpt/big-paper-audit/main/guide/index.html) · [Open the findings browser offline](docs/offline.md) · [Find the original sources](docs/sources.md) · [Download the public register](data/register.json) · [Read the data dictionary](docs/data-dictionary.md)

[Download the illustrated paper (HTML)](https://raw.githubusercontent.com/petergpt/big-paper-audit/main/paper/index.html) · [Download the illustrated README](https://raw.githubusercontent.com/petergpt/big-paper-audit/main/readme/index.html)

[Download the offline film player](https://raw.githubusercontent.com/petergpt/big-paper-audit/main/media/readme/science-reporter-one-take.html) · [Read the transcript](media/readme/science-reporter-one-take.md) · [Download captions](media/readme/science-reporter-one-take.vtt)

[Edition and file digests](data/edition.json) · [Rebuild the README film preview](src/film/README.md) · [Licenses and credits](NOTICES.md)
