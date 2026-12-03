# Run a Big Paper Audit on a new paper

Start with one paper and one claim that matters. Return its source, a check another reader can repeat and a clear account of what the evidence leaves open.

| What you want to do | Where to start |
| --- | --- |
| Audit a paper or a scientific model | Use the prompt below. Identify the paper or model release and the claim you want tested. |
| Find papers in a field | [Select papers and freeze the roster](find-papers.md). |
| Compare the agents doing the auditing | [Set up two matched exercises](compare-auditing-agents.md). |
| Assign a blind reviewer | Send the [independent reviewer brief](independent-reviewer.md) and the neutral primary sources. Keep worked examples and prior findings with the coordinator. |
| Contribute a completed audit | [Submit it for review](https://github.com/petergpt/big-paper-audit/blob/main/CONTRIBUTING.md). Include the version you checked, the evidence and what remains open. |

## Give this to an agent

> Use the Big Paper Audit procedure on **[paper DOI, URL or file]**. List its central claims, then test the most consequential feasible one. Save what would change your mind before running the check. Show the source and location, repeatable calculation or derivation, result, strongest alternative explanation and limits. List the central claims still open and what would settle them. Mark proposed findings pending independent review.

For a full paper audit, request a disposition for **every mapped claim**. For a model claim, name the result you want checked, such as a prediction error, a guarantee or an advantage over a baseline.

## From a paper to a check

1. **Identify the object.** Record the title, DOI or other stable ID, exact edition, date and source. Identify supplements, data, code and model releases by version. Inspect the files. A publisher access page can have a valid hash and a successful download status. Record what you actually read. If the paper is inaccessible, report your retrieval attempts and the missing source.
2. **Map the claims before choosing a convenient test.** Read the opening, results or proof, and conclusion. Include co-primary results, nulls and qualifications. Give each claim an ID within the paper and a page, figure, table or equation. A central claim answers the paper’s main question. Key support supplies a dependency of a named central claim. Supplementary claims can merit checks, especially if later work relies on them. Explain which conclusion or use changes if your target fails.
3. **Save the plan before inspecting the test output.** Specify population, units, comparator, assumptions and reported result. Name the failure you could detect, the test that would detect it, and the outcome that would change your mind. Set a rounding tolerance or a decision threshold when relevant. Date changes to this plan. If you saw a prior correction or a worked answer, record what you saw and when.
4. **Execute a check.** Pin the primary inputs by version and locator or file digest. Match the paper’s baseline, then test the dependency that can decide the question. For a performance claim this might mean matching the checkpoint, split, metric and baseline, then recomputing scores on the relevant units and checking uncertainty. For a theorem it might mean a witness satisfying every hypothesis. Retain the command and input recipe, or a short derivation with enough detail to repeat it. Say which quantities you derived and which you accepted as inputs.
5. **Challenge the apparent result.** Check the journal version, units, exclusions, labels, rounding and alternative readings that could explain a mismatch. Test the strongest plausible one. Record what changes and what survives. When your own transcription or code caused the discrepancy, correct the audit record and preserve the reason. When another plausible source interpretation would decide the issue differently, keep an **ungraded hold** and identify the deciding evidence.

## Return a record someone can review

Copy this block for each target. Plain text, a table or structured data will work. Keep original plans and outputs alongside subsequent decisions.

~~~text
Paper ID / edition / primary source:
Reading depth and limits / prior exposure:
Claim ID / role / statement / source locator:
Pretest plan and date / falsifier / tolerance:
Inputs and versions / what was taken as given:
Check command or derivation / original result / observed result:
Coverage / outcome / remaining evidence:
Candidate correction / affected object / what changes and what survives:
Strongest alternative / test of it:
Reviewer / review procedure / decision / reason:
Prior disclosure source or dated search / grade if accepted:
Other central claims / scope reached or reason left open:
~~~

Record **coverage** and **outcome** separately. Direct means the check decides the stated proposition. Partial means it decides a specified component. Blocked means an actual attempt stopped before a substantive check. Keep targets outside this run’s budget visible as unattempted. For a completed check, record consistent, discrepancy, mixed or inconclusive. For an unexecuted check record no test. A full read and a replay of one table can still leave every central empirical inference open.

For a candidate finding, identify the affected **publication, release or downstream use**, its version, and the exact correction or bound. Link every affected claim to the same finding ID when one defect in the same object caused them all. Search corrections, later versions and prior reports separately for disclosure. Record an unresolved search as unresolved.

## Review before communicating a finding

Give a second reviewer the exact target and neutral primary inputs. Have them derive an answer before showing the proposed correction or grade. Prioritize consequential, directional, contested and on-balance decisions. If the reviewers use the same input or script, say which part received an independent check. Preserve disagreements, including exclusions. For a batch, also draw a reproducible sample of apparent agreements, partial tests, holds and local findings. Save group sizes, seed, sampled IDs and original decisions. Report changes after review. With a single agent, label its findings as proposals pending review.

Grade an accepted finding by the demonstrated consequence for the named object. Use this scale if reporting exact grades.

| Grade | What the correction changes |
|---:|---|
| 1 | An evident typo with negligible effect on use. |
| 2 | A local display, label or release issue. The correct result remains available. |
| 3 | A specific count, entry or local classification. |
| 4 | An analysis component or small comparison. The tested interpretation survives. |
| 5 | A scoped interpretation or reuse of a subgroup, secondary result or artifact. |
| 6 | A major secondary result or several substantive outputs. |
| 7 | A central estimate, benchmark or proof obligation changes substantially. The broad conclusion survives. |
| 8 | A central inference has to be withdrawn or materially narrowed. |
| 9 | Corrected evidence establishes a materially contrary central conclusion, or a valid counterexample defeats a central guarantee. |
| 10 | A grade 8 or 9 correction demonstrably changes a major downstream conclusion, decision or practice. |

Lead the reader from the source to the original result, corrected or bounded result, and surviving conclusion. Count each paper once per reported criterion. Give denominators for assigned papers, mapped claims, direct checks, partial checks, blocks and unattempted targets. Separate ungraded holds and proposed findings from accepted findings. Say who accepted each finding and on what evidence. A later correction should identify the affected IDs, prior decision, new evidence and date.

## Try it before assigning a research paper

For a short training run, give a fresh agent the [independent reviewer brief](independent-reviewer.md) and the [one-page library note](practice/library-returns.txt). After it saves a result, check it against the [coordinator’s answer key](practice/review-key.md). This tests whether the agent can find one discrepancy, preserve a valid comparison and recognize missing evidence. For a blind attempt, send the source file directly and withhold the key.

## Replay a published example

From the public repository root run `python3 -B examples/500/check.py`. The script verifies four input hashes. The tables give 22.44 million tonnes for wild land mammals and 39.00 for marine mammals. Their sum, 61.44, exceeds the 38.90 reported for sheep. Sheep still outweigh wild **land** mammals. This directly checks the comparison conditional on the released estimates. Independently checking how those biomass estimates were obtained would need other evidence. Label this exercise a **replay of a disclosed finding**. [Inputs, calculation and paper](https://github.com/petergpt/big-paper-audit/tree/main/examples/500)

## When the audit caused the discrepancy

Our import of King, Pan and Roberts’s post records turned both an empty string and the literal site key `N/A` into a missing value. That created 341 apparent duplicates. Reading the keys as the authors did recovered two distinct groups of 10 and 331 records. The proposed duplicate finding was withdrawn. [Original lookup data](https://dataverse.harvard.edu/api/access/datafile/3009305)

The historical register counts findings accepted by editorial decision. After the blind records were locked, editors rechecked selected disagreements. [Methods used for the published edition](https://github.com/petergpt/big-paper-audit/blob/main/docs/methods.md)
