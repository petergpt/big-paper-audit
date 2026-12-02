# What did it cost to audit 1,000 papers?

**About $7 per paper.** At OpenAI’s Standard API prices on 2 December 2026, the recorded scientific work would have cost **$6,986.00**. GPT-6.2 Sol accounted for **$4,577.00** and GPT-6.2 Astra for **$2,409.00**, including web searches. The project ran on subscriptions. These figures estimate the price of the same usage through the API. [Usage and rates](../data/review-usage.json)

| Scientific work | Model tokens | Web searches | Estimated cost |
| --- | ---: | ---: | ---: |
| Original audit, including the separate November replication | $4,383.92 | $228.26 | **$4,612.18** |
| Independent Astra re-audit of all 1,000 papers | $2,104.97 | $29.69 | **$2,134.66** |
| Scientific coordination, comparison of findings and follow-up checks | $236.59 | $2.57 | **$239.16** |
| **Total** | **$6,725.48** | **$260.52** | **$6,986.00** |

The original audit covered the pilot, calibration, expansion to 1,000 papers, replication, and tests of individual claims. Sol did most of this work. Astra accounted for $35.18 of the original phase. The independent Astra teams then reviewed the fixed roster before seeing the earlier findings. The final row of scientific work includes resolving disagreements and rerunning individual checks against source data. [Audit methods](methods.md)

## How we counted

We matched each review assignment to its recorded model responses and counted each response ID once across all three phases. Across **120,457 responses**, the models processed **22.44 billion tokens**. That included 397,381,274 fresh input tokens, 21,971,991,552 cached input tokens and 70,169,880 output tokens. Reused context counts each time it is processed. Reasoning tokens are included in output. All recorded cache-write counters were zero. [Usage by phase, model and context length](../data/review-usage.json)

For each million tokens, Sol cost $2 for fresh input, $0.10 for cached input and $10 for output. Astra cost $8, $0.40 and $40 respectively. We applied the published long-context rates to each request over 272,000 input tokens. All 27,718 such requests used Sol. We estimated the web fee at $0.01 for each of 26,052 distinct completed web-search items and added no separate estimate for search content beyond recorded input. We summed unrounded amounts before rounding to cents. [Sol pricing](https://developers.openai.com/api/docs/models/gpt-6.2-sol) · [Astra pricing](https://developers.openai.com/api/docs/models/gpt-6.2-astra) · [Tool pricing](https://developers.openai.com/api/docs/pricing)

The estimate covers scientific work we could identify in retained usage records. We excluded the explorer, film, packaging and this cost analysis. Some turns combined auditing with editing or operations. We counted scientific actions within them when the evidence identified a distinct response. A further $291.97 of November usage covered mixed work whose scientific share could not be separated. It is outside the total. Subscription fees, staff time and local computing costs are also outside the estimate.
