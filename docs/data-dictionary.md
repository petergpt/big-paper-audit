# Public register data dictionary

This dictionary describes the public JSON register for one edition. Its seven top-level fields are the four row arrays `papers`, `claims`, `findings` and `holds`, the issue vocabulary `issueTypes`, the derived counts in `snapshot` and the reserved empty object `discoveryRoutes` (`{}`). A paper is the bibliographic unit. Each claim is a mapped statement on one paper. A finding records an issue the editors accepted within the scope of its evidence. A hold records an ungraded case and the reason the editors kept it outside the finding total. All identifiers and counts refer to the selected edition.

For the 97-paper headline, join publication findings to claims using both the paper ID and the linked claim ID. For the 1,531 checked claims with discrepancies, count claim rows and group by paper ID to find the 681 papers they came from. The methods give the exact filters for both measures. [Paper criteria](methods.md#how-we-counted-papers) · [Claim criteria and denominators](methods.md#how-we-counted-discrepancies)

In the tables below, **required** means the key must be present. **Optional** keys can be omitted. **Conditional** keys are required under the condition shown. A type ending in `?` also accepts JSON `null`. Lists contain zero or more items unless a rule below requires evidence. Text must contain a non-whitespace character, except for `readingLimits`. Integers must be JSON integers between 0 and 9,007,199,254,740,991 inclusive. Positive integers start at 1. Enumeration values are case-sensitive. Objects accept only the listed keys.

## Papers

| Field | Presence | Type | Meaning |
| --- | --- | --- | --- |
| `id` | Required | Text | Unique paper identifier. Treat the full string, including any slash, as one opaque key. |
| `title` | Required | Text | Paper title. |
| `field` | Required | Text | Subject field assigned to the paper. |
| `year` | Required | Positive integer? | Publication year when known. |
| `authors` | Required | List of text | Author credits. An empty list means the row supplies no names. |
| `authorsSource` | Optional | Text? | Provenance of the author credits. |
| `doi` | Optional | Text? | Digital object identifier when supplied. Use `id` to link rows. |
| `url` | Optional | URL? | Public link to the paper. |
| `tier` | Optional | Enum? | Paper tier, either `A` or `B`. The schema supplies no tier criteria. |
| `citations` | Optional | Integer? | Primary observed citation count. Zero is an observed count. |
| `citationBand` | Optional | Text? | Citation-count band label. The schema specifies no thresholds. |
| `citationSource` | Optional | Text? | Source of the primary citation observation. |
| `citationDate` | Optional | Text? | Date of that observation. |
| `citationUrl` | Optional | URL? | Link for the primary citation observation. |
| `citationMatch` | Optional | Text? | How the citation record was matched to the paper. |
| `citationMissingReason` | Optional | Text? | Explanation for a missing count. |
| `citationAlternates` | Optional | List of objects | Alternate index observations. Each entry has the fields below. |
| `readingDepth` | Optional | Enum? | Recorded extent of reading, one of `full`, `partial`, `abstract_only` or `unverified`. |
| `readingLimits` | Optional | String | Qualifications on reading coverage. The empty string is allowed when there is no limitation to report. |

### Alternate citation observations

| Field | Presence | Type | Meaning |
| --- | --- | --- | --- |
| `index` | Required | Text | Name of the citation index. |
| `citations` | Optional | Integer? | Count observed in that index. |
| `observedAt` | Optional | Text? | When the observation was made. |
| `match` | Optional | Text? | Match information for the indexed work. |
| `workUrl` | Optional | URL? | Link to the work in the index. |
| `sourceUrl` | Optional | URL? | Source of the observation. |

Citation counts depend on the index, match and observation date. Keep alternate observations separate from the primary count. The schema treats dates, bands, match descriptions and credit sources as text and prescribes no date format or closed vocabulary for them.

## Claims

| Field | Presence | Type | Meaning |
| --- | --- | --- | --- |
| `paperId` | Required | Text | References `papers.id`. |
| `id` | Required | Text | Claim identifier within this paper. The pair (`paperId`, `id`) is unique. |
| `role` | Required | Enum | Place in the paper's argument. `central` denotes a main claim, `key_support` a key supporting claim and `supplementary` an additional claim. |
| `coverage` | Required | Enum | Extent of the check. `direct` addresses the claim directly, `partial` checks a limited part and `blocked` records that no test was completed. |
| `outcome` | Required | Enum | Result of the check, using the codes below. |
| `outcomeGroup` | Required | Enum | Display group fixed by the outcome mapping below. |
| `statement` | Required | Text | Claim as mapped for review. |
| `locator` | Required | Text | Where to find the claim in its source. |
| `method` | Conditional | Text | How the check was performed. Required for direct and partial coverage. |
| `result` | Conditional | Text | What the check found. Required for direct and partial coverage. |
| `scope` | Conditional | Text | Bounds of the check. Required for direct and partial coverage. |
| `nextEvidence` | Conditional | Text? | Evidence needed to advance the check. Must be nonblank for partial or blocked coverage. |
| `derivation` | Optional | Text | Reasoning or calculation underlying the check. |
| `sourceEdition` | Optional | Text | Edition identified as the source of the row. |

Claims also accept the shared reference fields below. Read coverage and outcome together. A partial check can yield agreement within its stated scope. Blocked coverage and `not_tested` must occur together in both directions.

| Outcome | Required outcome group | Interpretation within the checked scope |
| --- | --- | --- |
| `consistent` | `Agreed` | The check agrees with the claim. |
| `discrepancy` | `Difference or caveat` | The check found a difference. |
| `mixed` | `Difference or caveat` | Parts of the result agree and others differ or require qualification. |
| `inconclusive` | `No clear result` | A check was made but its result does not settle the claim. |
| `not_tested` | `No completed test` | The claim was blocked. |

## Findings

For the unified-v1 register, also used in the unified-v1-film-v2 publication, the editors accepted Astra’s proposed findings by default at the scope of the recorded evidence. They retained earlier findings on other issues and counted repeated accounts of the same defect in the same object once. Independent checking during the merge covered specific documented disagreements.

| Field | Presence | Type | Meaning |
| --- | --- | --- | --- |
| `paperId` | Required | Text | References `papers.id`. |
| `id` | Required | Positive integer | Finding identifier, unique across findings. |
| `claimId` | Required | Text? | Primary linked claim on this paper, when designated. |
| `claimIds` | Required | List of text | All linked claim IDs on this paper. An empty list marks a paper-only finding. |
| `grade` | Required | Integer 1–10 | Finding grade. The severity bands are given below. |
| `severity` | Required | Enum | Band determined by grade. Grades 1–4 are `Local`, 5–7 are `Material` and 8–10 are `Critical`. |
| `scopeType` | Required | Enum | Where the issue applies. `publication` refers to the published work, `release` to released material and `downstream` to subsequent use. |
| `issueType` | Required | Enum | Public issue category from the seven-entry taxonomy below. |
| `mechanism` | Optional | Enum? | Recorded mechanism. Accepts any issue type key, `other` or null. Read the issue category independently when the cause is uncertain. |
| `impact` | Required | Enum | Effect of the finding, defined below. |
| `novelty` | Required | Enum | Status of prior reporting, defined below. |
| `role` | Optional | Enum | Role of the affected claim (`central`, `key_support`, `supplementary`) or `context_only` for context. |
| `headline` | Optional | Text | Short title for the issue. |
| `detail` | Required | Text | Account of the finding. |
| `reported` | Optional | Text | What the source originally reported. |
| `corrected` | Optional | Text | Correction supported by the check. |
| `consequence` | Required | Text | What changes as a result of the finding. |
| `whatHolds` | Optional | Text | Parts of the result or argument that still hold. |
| `scope` | Required | Text | Specific bounds of the finding. |
| `gradeReason` | Required | Text | Rationale for the grade. |
| `testResult` | Conditional | Text | Result of the decisive check. At least one of this field and `derivation` is required. |
| `derivation` | Conditional | Text | Reasoning or calculation establishing the finding. May accompany or supply the decisive check. |
| `priorityEvidence` | Required | Text | Evidence bearing on priority or prior reporting. |
| `plain` | Optional | Object | Plain-language account. When present, both `claim` (text describing the claim) and `result` (text describing the result) are required. |
| `sourceLabel` | Optional | Text | Display label for the finding's source. |
| `sourceEdition` | Optional | Text | Edition identified as the source of the row. |

Findings also accept the shared reference fields below. In both findings and holds, each linked claim must exist on the same paper. A link list cannot contain duplicates and must include the primary claim if one is given. A null primary can coexist with a nonempty list. Count findings by finding ID, and claim links by list membership. A finding linked to several claims still counts once.

**Impact** records what changed within the stated scope. `interpretation_corrected` indicates a revised interpretation, `estimate_changed` a revised estimate and `reuse_corrected` a correction to reuse. The remaining codes describe the effect on the affected claim or result as `weakened`, `overturned` or `strengthened`.

**Novelty** records the status of earlier reporting of the issue. `reported_before` indicates earlier reporting, `no_prior_found` means the review found no prior report, and `unresolved` means priority remains open. Read this status alongside `priorityEvidence`. A search that found no prior report cannot establish that none exists.

### Public issue taxonomy

The register's `issueTypes` object maps each key below to the public vocabulary entry. Every entry contains three text fields, `label` (display name), `definition` (category meaning) and `example` (illustration). The schema requires the entire vocabulary object to match the public definitions.

| Key | Public label | When it applies |
| --- | --- | --- |
| `reporting` | Reporting errors and overstated claims | Presentation or documentation gives an incorrect value, label or description, or a claim exceeds the evidence. |
| `calculation` | Calculation and code errors | A formula, calculation or program gives a wrong result, applies the wrong rule or fails on intended inputs. |
| `statistics` | Study design and statistical analysis errors | Design, comparison or treatment of uncertainty affects an estimate or inference. |
| `data` | Data and sample errors | Records are missing, incorrect, duplicated, ineligible or assembled incorrectly. |
| `proof` | Proof gaps and model limits | A proof needs an additional justification or assumption, or a covered case defeats a guarantee or prediction. |
| `measurement` | Measurement and classification errors | Definition, measurement, calibration or description yields an incorrect value, unit or category. |
| `reproduction` | Unexplained differences from reported results | A reconstruction or archived output differs from the report and available records leave the cause open. |

## Holds

| Field | Presence | Type | Meaning |
| --- | --- | --- | --- |
| `paperId` | Required | Text | References `papers.id`. |
| `id` | Required | Text | Identifier unique across holds. |
| `detail` | Required | Text | Description of the case under consideration. |
| `rationale` | Required | Text | Reason for holding the case. |
| `claimId` | Optional | Text? | Primary claim on this paper, when designated. |
| `claimIds` | Optional | List of text | All linked claims on this paper. If omitted, the schema uses the primary claim alone when given, otherwise an empty list. |
| `rationaleKind` | Optional | Text | Label for the kind of rationale. The schema leaves the vocabulary open. |
| `plainClaim` | Optional | Text | Plain-language description of the claim. |
| `plainResult` | Optional | Text | Plain-language account of the result. |

Holds also accept the shared reference fields below. Keep a hold distinct from a claim with blocked coverage. The hold describes an admission decision, while coverage describes how far a claim was checked. The public schema supplies no former-finding ID or redirect field.

## Shared source and evidence references

These fields identify sources for individual claims, findings and holds. Follow the paper ID to find the parent publication.

| Field | Type | Meaning |
| --- | --- | --- |
| `sourceUrl` | URL? | Direct public source link for the row. |
| `sources` | List of objects | Structured source references with the fields below. |

| Field of a source object | Type | Meaning |
| --- | --- | --- |
| `url` | URL? | Public link to the source. |
| `locator` | Text? | Location or citation identifying the relevant material. |
| `role` | Text | How the source is used. This is free text. |
| `version` | Text | Source version. |
| `sha256` | Text | SHA-256 digest written as exactly 64 lowercase hexadecimal characters. |

Sources retain public URLs and scientific locators when available. Working evidence paths and access links have been removed. Some rows identify their source through the parent paper. See the edition record for the sanitized register digest.

## Snapshot

The register derives `snapshot` from its public rows and validates its contents against that derivation. Each field below is required. Count maps are objects keyed by the observed code or label with integer row counts. A category with no observations need not appear.

| Field | Type | What is counted |
| --- | --- | --- |
| `paperCount` | Integer | Paper rows. |
| `claimCount` | Integer | Claim rows. |
| `findingCount` | Integer | Admitted finding rows. |
| `holdCount` | Integer | Hold rows. |
| `papersWithFindings` | Integer | Distinct paper IDs appearing in findings. |
| `findingsWithClaimLinks` | Integer | Findings with a nonempty `claimIds` list, counted once each. |
| `coverageCounts` | Count map | Claims by coverage. |
| `roleCounts` | Count map | Claims by role. |
| `outcomeCounts` | Count map | Claims by outcome. |
| `outcomeGroupCounts` | Count map | Claims by display group. |
| `citationBandCounts` | Count map | Papers with a supplied band, grouped by band. |
| `citationCountPresent` | Integer | Papers with a non-null primary citation count, including zero. |
| `citationPeriod` | List of text | First and last supplied primary citation dates in string sort order (two entries even when equal), or an empty list when no dates are supplied. |
| `authorsCount` | Integer | Papers with at least one author credit. Each paper counts once. |
| `authorCreditCounts` | Count map | Papers with both a nonempty author list and a credit source, grouped by that source. |

For the discrepancy share, divide the number of checked claims with outcome `discrepancy` by the number with `direct` or `partial` coverage. A `mixed` outcome enters the denominator only. The display group `Difference or caveat` combines both outcomes. For the share of roster papers with an accepted finding, divide `papersWithFindings` by `paperCount`. That measure includes findings scoped to a release or downstream use. Neither share estimates the proportion of papers in the literature with errors.

A paper with all central claims directly checked must have at least one mapped central claim and direct coverage for every such claim. The analogous all-claims measure requires at least one mapped claim.
