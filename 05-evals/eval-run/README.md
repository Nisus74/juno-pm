# First eval run · Juno grouping

The Module 5 rubric was written around one fear: Juno merges reports that sound alike but need different fixes, and the PM repeats the merged number in planning. This folder tests that fear on real model output instead of an imagined example.

## What was run

- **Two sample weeks with hand labels.** [`reports.json`](reports.json) holds 28 cleanly worded reports. [`reports-hard.json`](reports-hard.json) holds 24 vague ones, where single sign-on errors, missing reset emails and early sign-outs all arrive as "can't log in" or "locked out". Each report carries the theme it belongs to (`golden`). Both weeks are synthetic, written for this test.
- **Two grouping prompts.** [`group-themes-v1.md`](prompts/group-themes-v1.md) follows the PRD's `model.groupThemes` job. [`group-themes-v2.md`](prompts/group-themes-v2.md) adds one rule: reports belong together only when one fix would resolve all of them.
- **12 groupings.** Each prompt ran 3 times on each week, every run in a fresh Claude Sonnet session given only the prompt and the reports in a different shuffled order ([`inputs/`](inputs/)). The model never saw the labels. Outputs are in [`outputs/`](outputs/). These sessions stood in for the API: no structured-output schema, effort setting, token counts, cost or latency were captured, so the PRD's cost table is still an estimate.
- **2 known-bad controls.** [`controls/`](controls/) holds a run edited to merge the SSO and reset reports. Control A is checked against a real second pass that splits them. Control B is compared with itself, standing in for a second pass that makes the same mistake.
- **Code scoring.** [`score.py`](score.py) copies part of the PRD's code: the partition check, account counts, confidence, the two-pass stability check and the split display for an unstable theme. The other PRD checks (citations, numbers, redaction, style, Slack limits) aren't implemented here and renders each digest as the PM would see it in [`digests/`](digests/). It then scores the two rubric questions that labels can answer: one problem per theme, and doubt shown where it's needed.
- **A model judge.** A separate session scored all 14 digests against the rubric, never shown the labels or told which digests were built to fail ([`prompts/judge.md`](prompts/judge.md)). It ran three times: on the first rubric anchors ([round 1](judge/scores-round1.json)), on the reworded anchors while able to read the rubric file and its findings ([round 2](judge/scores-round2.json), so not blind), and on the reworded anchors with only the [Dimensions table](prompts/rubric-dimensions.md) ([round 3](judge/scores.json)).

Run `python3 score.py` from this folder to rebuild [`results.md`](results.md) and the digests. It makes no model calls.

## What it found

| Finding | Evidence | What changed |
|---|---|---|
| No drift on these weeks | 12 of 12 groupings matched the labels exactly, with both prompts | Prompt v2 showed no gain as a main prompt. Its next use is as a differently worded pass B, which hasn't been tested. The next run needs 120+ reports with long threads |
| The model's own "this merge is a guess" flag caught nothing | It flagged 6 of 78 themes, all correct groupings. The webhook theme alone was flagged in 4 of 6 runs on the vague week, so its confidence flipped between High and Medium on the same evidence. A rule counting a flag from either pass was tried and made more themes flip, so it was dropped | PRD 06 marks the flags unvalidated: measure them on the golden set, then keep or drop them |
| The split display works, but the rubric is unclear about it | Control A's top line reads "Login failures may be 2 problems. Largest part: 5 accounts" instead of "8 accounts". The judge scored that split theme 5 on "One problem per theme"; the labels say 1 | Confirms the PRD change from the Module 4 tests. Whether a split display earns a 5 is the first question for human calibration |
| Code can't catch a confident wrong merge | Control B renders "Login failures: 8 accounts, 9 reports" at High with no flag. None of the PRD's 10 checks looks at whether a merge makes sense | This is why the rubric needs a person |
| The judge depends on the anchors | Round 1: it agreed with the labels on 8 of 14 digests for "doubt shown". All 6 disagreements were correct groupings of vaguely worded reports that it called unsupported. Rounds 2 and 3, on reworded anchors: 14 of 14, and it still failed control B. That's in-sample: the anchors were reworded on these same digests | The anchors now say what counts as a reasonable placement. I wrote both the reports and the labels, so a human reviewer has to confirm the rewording before the judge scores anything |

## Next steps

- **Human scores.** Before Juno is built, a person scores the 14 digests listed in [`human/scores-template.csv`](human/scores-template.csv) with the rubric and compares the result with the judge and the labels. It's outside this course submission.
- **Drafts.** No `model.writeDrafts` output was generated, so the clarification question went unscored.
- **Production setup.** A 120-report hard week on `claude-sonnet-5-5` through the API, with structured outputs and logged tokens, cost and latency, is the next run.
- **Scale.** Two small synthetic weeks are a start, not proof. Real weeks and larger synthetic ones go into the golden set before launch.
