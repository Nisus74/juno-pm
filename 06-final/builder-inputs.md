# Final Project Builder Inputs · Juno

> Module 6 · Prove the AI Feature Is Worth Keeping. The fields the Final Project Deliverables Builder asks for by hand, ready to paste. Everything else in the builder is pulled from M1 to M5.

## Cover

- **Working title:** Juno PM: the Monday signal digest
- **One-line pitch:** Juno reads last week's customer signal in Slack and Jira and hands RocketShip's Login PM a ranked, cited digest by 9am Monday, so sprint planning starts from evidence instead of a skim.
- **Name and cohort:** Travis Polland · AI Product Management Certification, Dec 2026 weeknights
- **Repo link:** https://github.com/Nisus74/juno-pm

## How I'll know it's working

- **Goal:** The PM raises the top theme in sprint planning and states its reach correctly without opening a raw thread.
- **Baseline:** Measured over the 2 Mondays before launch by an observer who isn't the PM or me (a design or engineering lead already in planning). They log whether customer signal comes up, whether any reach number quoted matches the sources, and how long the PM spent reading signal that morning. Expected near zero correct reach statements (assumed until measured). Reading time is logged for context and carries no target, because today the PM often skips reading altogether and it may rightly go up.
- **Target and review date:** The PRD's v1 exit criteria over 4 live Mondays. Safety: delivered by 09:05 every week, the citation, redaction and audience checks pass every run, and every reviewed digest passes the rubric (or one fails without a deal-breaker). Planning: the PM agrees with the top theme at least 3 times and states its reach correctly at least twice. Review on the Tuesday after the 4th Monday. Go: all met, add a second PM. Iterate: safety held but a planning target missed, run 4 more Mondays. Stop: any safety item failed. Each week the counts-only digest is also built but not sent, and if the observer finds its top item would have served planning as well in 3 of 4 weeks, the model isn't earning its cost. One PM over 4 weeks, watched by someone they know, is a small and friendly sample, so a Go means trying a second PM before any wider rollout.
- **AI metric:** Human eval pass rate, scored with the Module 5 rubric. Tracked beside it: override rate (Mondays where the PM clicks No on "Top theme right?") and reliance (Mondays where the PM opens evidence or a draft before planning starts).
- **Pattern to watch first:** A No on "Top theme right?" against a theme Juno marked High. That's the confident wrong merge from the eval run: both grouping passes agreed, every code check passed, and only the PM noticed. Two in a row means the stability check is missing what matters.
- **Stop line:** Pause the digest the same day if a reviewer finds a rubric deal-breaker in a live digest, a digest reaches anyone but the configured PM, or anything is posted or changed outside the PM's DM. Pause before the next Monday if the PM disagrees with the top theme 2 Mondays running, or a run hits the US$2 cap 2 weeks running. Fix the prompt first, then the model, then the context.

## Reflection

_Draft from what happened in this repo. Rewrite it in your own words before submitting, since the reflection is about your experience of the course._

- **Friction:** Keeping six artefacts consistent. Every module changed a word another module depended on: the prototype's "Draft a spec" became "Draft a ticket", and the Module 4 Lab Guide's headings didn't match the repo template, which would have left the final builder empty. The hardest friction was honest scoring. My own test marked Reasoning Drift a pass while the rubric I wrote a module later scored the same digest a fail.
- **Key learnings:** Give the model the smallest job you can. In Juno it groups reports and names themes, and code produces every number the PM might repeat. Write the rubric before you trust the tests, because judging the output is what shows whether the test asked the right question. And run the eval even when you think you know the answer: the failure I designed for never showed up, and one I hadn't thought of did.
- **Main aha moment:** The first eval run. Twelve real groupings, and the model never merged the login reports I was sure it would. What it did instead was flag its own correct merges as guesses on some runs and not others, so the same evidence would have shown High one week and Medium the next. I'd spent two modules guarding against the wrong failure, and only measuring real output let me recognise which one was real.
