# Compare two agents on a paper audit

Can an agent choose a consequential claim to test? Can it decide a particular claim when given the same evidence as another agent? Run two paired exercises to answer these questions. The Big Paper Audit found that two passes could reproduce the same pooled result and still test different claims about individual firms. The published register combines findings from both passes through editorial acceptance and targeted checks. Its contents can suggest practice cases. Measuring accuracy requires independently established answers at the scope being scored. [Edition methods](https://github.com/petergpt/big-paper-audit/blob/main/docs/methods.md)

## Give this to the coordinating agent

> Compare [model and settings A] and [model and settings B] on [paper roster] with [budget per paper] for each. Freeze the conditions and reference decisions before running the agents. Run free claim discovery and assigned-target checks in separate fresh sessions. Return the original reports, evidence, paired score table, costs, unresolved decisions and any exposure to answers. If you cannot establish an independent reference for a target, mark its accuracy unscored.

## Set up the comparison

1. **Freeze the assignments.** Select papers prospectively using the [paper audit guide](run-an-audit.md). Give each system the same papers in each exercise. Reserve fresh or unpublished test cases where possible. Keep papers used to tune prompts in a separate practice set. Log known exposure to earlier findings, accidental exposure during search, and the resulting limitations on claims of blind discovery.
2. **Freeze the conditions.** Save the prompt, model and version, reasoning setting, agent software, tools, source access, budget per paper, stop rule and number of runs. Choose the budget unit that fits the question, such as dollars or elapsed time. Give both agents the same allowance in that unit, including delegated work and retries. Record actual use. A configuration change defines a new comparison.
3. **Prepare an independent reference.** For the assigned exercise, have a reviewer establish each answer from primary evidence before seeing either agent's output. Save the exact proposition, version, deciding evidence, tolerances and consequence. Include both demonstrably defective targets and matched targets whose stated result can be verified. Keep the answers sealed. Document which findings count as the same defect. Reserve a separate group of source-limited cases if appropriate abstention matters.

## Give each system both tasks

| Exercise | Instructions for each agent | What to compare |
| --- | --- | --- |
| Free selection | Give the paper, the audit instructions and the allowed evidence routes. Have the agent map central claims, choose tests, preserve calculations and report open claims. | Which central claims and dependencies each agent tested, confirmed distinct findings per assigned paper, and the evidence behind its strongest correction. |
| Assigned target | In a fresh session, give both agents identical neutral propositions, source versions and input access. Withhold expected verdicts and defect hints. Ask for a repeatable check, scoped conclusion and unresolved inputs. | Decision accuracy, evidence quality and ability to recognize a limit on the same target. |

Keep the exercises isolated. Lock and hash each agent's reports and evidence before revealing answers or sharing the other agent's work. Record post-lock replays and repairs as follow-ups. A reviewer who has read the report can coordinate fresh workers using only the instructions and their assignments.

## Score and report

Mask agent identities during adjudication. For free selection, assemble the union of proposals and have a reviewer reproduce or adjudicate each against primary evidence, including genuinely new findings. Merge duplicate causes on the same object. Record supported, rejected and unresolved counts. Report confirmed proposals divided by adjudicated proposals and show how many proposals still await a decision. Review a seeded sample of unflagged or partial targets to look for misses. Give its sampling frame and actual sample size. Recall across an open literature search has an unknown denominator.

For the assigned exercise, report these fractions with counts for **each** system.

- **Detection on reference defects** = defective targets correctly identified with the right mechanism, object and reproducible evidence / all assigned reference-defective targets.
- **False alarms on verified controls** = verified control targets wrongly called defective / all assigned verified controls. Also report correct supported decisions, abstentions, timeouts and missing outputs on each class. Silence alone earns no credit for a correct decision.
- **Direct coverage** = targets for which the executed evidence decides the full assigned proposition / all assigned targets. Record partial checks, blocked attempts and unattempted targets separately.

For example, a system that correctly identifies six of eight reference defects and times out on two detects **6/8**. One false alarm among twelve verified controls gives **1/12**. For each target tally whether both systems succeeded on the same target, only A did, only B did, or neither did. With several targets or repeats per paper, keep each paper together when estimating uncertainty. A small pilot can report the exact paired counts.

Publish the assignments, prompts, model settings, anonymized decisions, adjudication evidence, exposure log and per-run costs. Report time and cost per assigned paper alongside the findings, including failed runs. Show reviewer effort separately from agent execution. Identify estimated charges and measured charges separately. The project's historical cost totals cover different phases of scientific work. A prospective paired run supplies the basis for a per-model comparison. [Historical cost accounting](https://github.com/petergpt/big-paper-audit/blob/main/docs/review-cost.md)
