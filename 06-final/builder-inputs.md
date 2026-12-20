# Final Project Builder Inputs · Juno

> Module 6 · Prove the AI Feature Is Worth Keeping. The fields the Final Project Deliverables Builder asks for by hand, ready to paste. Everything else in the builder is pulled from M1 to M5.

## Cover

- **Working title:** Juno PM: the Monday signal digest
- **One-line pitch:** Juno reads last week's customer signal in Slack and Jira and hands RocketShip's Login PM a ranked, cited digest by 9am Monday, so sprint planning starts from evidence instead of a skim.
- **Name and cohort:** Travis Polland · AI Product Management Certification, Dec 2026 weeknights
- **Repo link:** https://github.com/Nisus74/juno-pm

## How I'll know it's working

- **Goal:** The PM raises the top theme in sprint planning and states its reach correctly without opening a raw thread.
- **Baseline:** Measured over the 2 Mondays before launch, by an observer who isn't the PM or me (a design or engineering lead who already attends planning). They log whether customer signal comes up, whether any reach number quoted matches the sources, and how many minutes the PM spent reading signal that morning. Expected near zero correct reach statements (assumed until measured).
- **Target and review date:** After 4 live Mondays: the PM states the top theme's reach correctly at least twice, agrees with the top theme at least 3 times, and spends at least half the baseline reading time. Review on the Tuesday after the 4th live Monday. Go: add a second PM, which needs reports scoped per PM first. Iterate: 2 of the 3 targets met, so fix the weakest and run 4 more Mondays. Stop: 1 or none.
- **AI metric:** Human eval pass rate, scored with the Module 5 rubric. Launch gate 18 of 20 calibration digests, then every reviewed live digest passes, or one fails without a deal-breaker. Undo rate (Undos per call shown) is tracked alongside, with no target until the first 4 weeks set one.
- **Pattern to watch first:** A No on "Top theme right?" against a theme Juno marked High. That's the confident wrong merge from the eval run: both grouping passes agreed, every code check passed, and only the PM noticed. Two in a row means the stability check is missing what matters.
- **Stop line:** Pause the digest the same day if a reviewer finds a rubric deal-breaker in a live digest, a digest reaches anyone but the configured PM, or anything is posted or changed outside the PM's DM. Pause before the next Monday if the PM disagrees with the top theme 2 Mondays running, or a run hits the US$2 cap 2 weeks running. Fix the prompt first, then the model, then the context.

## Reflection

_Draft from what happened in this repo. Rewrite it in your own words before submitting, since the reflection is about your experience of the course._

- **Friction:** Keeping six artefacts consistent. Every module changed a word another module depended on: the prototype's "Draft a spec" became "Draft a ticket", and the Module 4 Lab Guide's headings didn't match the repo template, which would have left the final builder empty. The hardest friction was honest scoring. My own test marked Reasoning Drift a pass while the rubric I wrote a module later scored the same digest a fail.
- **Key learnings:** Give the model the smallest job you can. In Juno it groups reports and names themes, and code produces every number the PM might repeat. Write the rubric before you trust the tests, because judging the output is what shows whether the test asked the right question. And run the eval even when you think you know the answer: the failure I designed for never showed up, and one I hadn't thought of did.
- **Main aha moment:** The first eval run. Twelve real groupings, and the model never merged the login reports I was sure it would. What it did instead was flag its own correct merges as guesses on some runs and not others, so the same evidence would have shown High one week and Medium the next. I'd spent two modules guarding against the wrong failure, and only measuring real output let me recognise which one was real.
