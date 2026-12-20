# Final Project Builder Inputs · Juno

> Module 6 · Prove the AI Feature Is Worth Keeping. The fields the Final Project Deliverables Builder asks for by hand, ready to paste. Everything else in the builder is pulled from M1 to M5.

## Cover

- **Working title:** Juno PM: the Monday signal digest
- **One-line pitch:** Juno reads last week's customer signal in Slack and Jira and hands RocketShip's Login PM a ranked, cited digest by 9am Monday, so sprint planning starts from evidence instead of a skim.
- **Name and cohort:** Travis Polland · AI Product Management Certification, Dec 2026 weeknights
- **Repo link:** https://github.com/Nisus74/juno-pm

## How I'll know it's working

- **Goal:** The PM raises the top theme in sprint planning and states its reach correctly without opening a raw thread.
- **Baseline:** Measured in the 2 Mondays before launch. I sit in on planning and log whether customer signal comes up at all, whether any reach number quoted is right when checked against the sources, and how long the PM spent reading signal that morning. Today the PM skims a few threads or goes in blind, so I expect the baseline to be close to zero correct reach statements.
- **Target and review date:** The PM states the top theme's reach correctly in at least 2 of the first 4 live Mondays and agrees with the top theme in at least 3 of them. Review after the 4th live Monday, against each week's run record.
- **AI metric:** Human eval pass rate, scored with the Module 5 rubric. Target: 18 of 20 calibration digests pass before launch, and at least 90% of reviewed live digests pass across the first 4 Mondays.
- **Pattern to watch first:** A No on "Top theme right?" against a theme Juno marked High. That is the confident wrong merge (Digest B in the rubric): both grouping passes agreed, every code check passed, and only the PM noticed. Two in a row means the stability check is missing what matters.
- **Stop line:** Pause the digest the same day if a reviewer finds any rubric deal-breaker fail in a live digest, if a digest reaches anyone except the configured PM, or if anything is posted or changed outside the PM's DM. Pause and fix before the next Monday if the PM disagrees with the top theme 2 Mondays running, or a run hits the US$2 cap 2 weeks running. Fix the prompt first, then the model, then the context.

## Reflection

_Draft from what happened in this repo. Rewrite it in your own words before submitting, since the reflection is about your experience of the course._

- **Friction:** Keeping six artefacts consistent. Every module changed a word another module depended on: the prototype's "Draft a spec" became "Draft a ticket" in the PRD, and the Module 4 Lab Guide's headings didn't match the repo template, which would have left the final builder empty. Writing in plain, specific language also took longer than deciding Juno's behaviour. The M3 PRD went from a reviewer score of 33 to 47 out of 50 over seven review rounds, and several of those rounds went on plain language rather than requirements.
- **Key learnings:** The model should do the smallest job possible. In Juno it groups reports and names themes, and code produces every number, link and key the PM might repeat. Code can check most of a digest, and the part it can't check is exactly where human evaluation earns its cost. Ship the lowest autonomy level that does the job: level 2 was enough, because nothing Juno does needs write or send.
- **Main aha moment:** Running the Module 4 test cases against a PRD I thought was finished. Two of three failed. A revoked Jira token would have hidden an open outage behind a calm "Top signal" opener, which is the silent failure the PRD was written to prevent. Fixing the PRD and re-running until all three passed taught me more than writing it did. The rubric then showed the next layer: a digest can pass every safety check and still hand the PM a headline they can't use.
