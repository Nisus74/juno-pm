# Review log · Modules 4 to 6

Three sceptical reviews of the Module 4 to 6 work, each by a fresh Claude session briefed as a Product School instructor and a senior AI engineer, scoring the course's four grading criteria plus production readiness, out of 10 each. None of them saw an earlier review.

| Review | Concepts | Credibility | Clarity | Strategy | Production | Total |
|---|---|---|---|---|---|---|
| 1, first draft | 7 | 6 | 6 | 6 | 6 | 31 |
| 2, after the eval run and four test rounds | 7 | 6 | 5 | 6 | 6 | 30 |
| 3, after review 2's fixes | 7 | 6 | 7 | 6 | 5 | 31 |

The totals barely moved, and the reasons did. Each review scored the work as it stood, so new material brought new things to check. What each one found, and what changed:

- **Review 1.** Module 4 marked Reasoning Drift a pass while Module 5 scored the same digest a fail. The rubric's example digests were constructed but read as measured, and the rubric couldn't be run as written. Changed: the PRD now shows an unstable merge as its parts, Duplicates replaced Wrong Action as a test case, and the eval run replaced the constructed examples with real output.
- **Review 2.** Claims ran ahead of the eval code: a rule written into the PRD wasn't in `score.py`, a judge count was off by one, and the M6 reading-time target was met by doing nothing. Changed: the scorer, the counts, a single go, iterate or stop rule shared by M6 and the PRD, and plainer level and loop reasoning.
- **Review 3.** The "either pass" flag rule review 2 asked for made confidence flip more often, and the self-flag had never caught a real problem. The round 2 judge could see the eval findings. Changed: the rule was dropped and the flag marked unvalidated, the judge re-ran with only the Dimensions table, and "every code check" now says which checks actually ran.

What none of the reviews could close from here, all three named:

- **Human scores.** The rubric has only been applied by a model judge. Travis and the support lead scoring [the 14 digests](../05-evals/eval-run/human/scores-template.csv) is the single biggest gain left.
- **A production-shaped run.** A 120-report hard week through the API on `claude-sonnet-5-5`, with structured outputs and measured tokens, cost and latency.
- **A business case.** Juno v1 serves one PM. Nothing yet sizes the PM time saved or the route to the "thousands of untouched tickets" in the course brief.

The lesson from the log: an AI reviewer is noisy at the level of a total score and consistent about what's wrong. Read the findings and treat the number as noise.
