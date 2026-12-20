# First eval run · Juno grouping

The Module 5 rubric was written around one fear: Juno merges reports that sound alike but need different fixes, and the PM repeats the merged number in planning. This folder tests that fear on real model output instead of an imagined example.

## What was run

- **Two sample weeks with hand labels.** [`reports.json`](reports.json) holds 28 cleanly worded reports. [`reports-hard.json`](reports-hard.json) holds 24 vague ones, where single sign-on errors, missing reset emails and early sign-outs all arrive as "can't log in" or "locked out". Each report carries the theme it belongs to (`golden`). Both weeks are synthetic, written for this test.
- **Two grouping prompts.** [`group-themes-v1.md`](prompts/group-themes-v1.md) follows the PRD's `model.groupThemes` job. [`group-themes-v2.md`](prompts/group-themes-v2.md) adds one rule: reports belong together only when one fix would resolve all of them.
- **12 groupings.** Each prompt ran 3 times on each week, every run in a fresh session on Claude Sonnet with the reports in a different shuffled order ([`inputs/`](inputs/)). The model never saw the labels. Outputs are in [`outputs/`](outputs/).
- **2 known-bad controls.** [`controls/`](controls/) holds a run edited to merge the SSO and reset reports. Control A is checked against a second pass that splits them; control B against a second pass that makes the same mistake.
- **Code scoring.** [`score.py`](score.py) copies the behaviour of the PRD's code (partition check, account counts, confidence, the two-pass stability check, the split display for an unstable theme) and renders each digest as the PM would see it in [`digests/`](digests/). It then scores the two rubric questions that labels can answer: one problem per theme, and doubt shown where it's needed.
- **A model judge.** A separate session scored all 14 digests against the rubric, blind to the labels and to which digests were built to fail ([`prompts/judge.md`](prompts/judge.md), [`judge/scores.json`](judge/scores.json)).

Run `python3 score.py` from this folder to rebuild [`results.md`](results.md) and the digests. It makes no model calls.

## What it found

| Finding | Evidence | What changed |
|---|---|---|
| No drift on these weeks | 12 of 12 groupings matched the labels exactly, with both prompts | Prompt v2 isn't shipped: no measured gain. The next run needs 120+ reports with long threads |
| The model's own "this merge is a guess" flag is noisy | The webhook theme was flagged in 4 of 6 runs on the vague week, flipping its confidence between High and Medium on the same evidence | PRD 06: a flag from either grouping pass counts. That theme is now Medium in 6 of 6 runs |
| The split display works | Control A's top line reads "Login failures may be 2 problems. Largest part: 5 accounts" instead of "8 accounts" | Confirms the PRD change made after the Module 4 tests |
| Code can't catch a confident wrong merge | Control B passes every code check and ships "Login failures: 8 accounts, 9 reports" at High | This is why the rubric needs a person |
| The judge isn't ready to grade alone | It agreed with the labels on 8 of 14 digests for "doubt shown". All 6 disagreements were correct groupings of vaguely worded reports that it called unsupported. It caught control B | Rubric anchors now say what counts as a reasonable placement. The judge must pass the same agreement bar as a human reviewer before it scores anything |

## What's still missing

- **Human scores.** [`human/scores-template.csv`](human/scores-template.csv) lists all 14 digests. Travis and the support lead score them with the rubric, then compare against the judge and the labels.
- **Drafts.** No `model.writeDrafts` output was generated, so the clarification question went unscored.
- **Scale.** Two small synthetic weeks are a start, not proof. Real weeks and larger synthetic ones go into the golden set before launch.
