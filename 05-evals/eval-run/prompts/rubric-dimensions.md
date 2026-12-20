# Juno digest rubric: dimensions only

Copied from `05-evals/human-rubric.md` so a judge can score without seeing the eval findings.

## Dimensions

| Dimension | Question | Scale | 1 or No | 3 | 5 or Yes |
|---|---|---|---|---|---|
| Claims match the evidence (deal-breaker) | Does every theme name and Evidence line say only what its cited reports say? | Yes / No | A name or Evidence line states something no cited report says: a cause nobody reported, an account that isn't there or a symptom no report describes | n/a | Every statement traces to a cited report. Placing a vaguely worded report in a theme by a reasonable reading of its symptom counts as grouping, which the next questions score |
| Doubt shown where it's needed (deal-breaker) | When a theme mixes problems or rests on a guess, does that theme say so? | Yes / No | A theme mixes problems that need different fixes and shows High confidence with no `NEEDS CLARIFICATION`, so the PM has no reason to doubt it | n/a | Every mixed or guessed theme is marked down, flagged or shown split. A theme that is one problem needs no flag |
| One problem per theme | Would one fix resolve every report in this theme? | 1 to 5 | Mixes problems that need different fixes, such as SSO errors and reset emails under one name | One problem, with 1 or 2 stray reports that belong elsewhere | One problem, and alike-sounding problems sit in separate themes or separate parts |
| Theme name a PM can say in planning | Could the PM read this name aloud in planning and have the engineering lead know which fault it means? | 1 to 5 | The name hides a split or points at the wrong fault, such as "Login failures" over two problems | Accurate but broad, so the engineering lead would ask which login problem | Names the symptom an engineer would search for, such as "SSO login bounces back", in 6 words or fewer |
| Clarification ask worth sending | If the digest asks the support lead to confirm this theme, could they answer in one read? Score n/a when there's no ask, and leave it out of the average | 1 to 5 | Wouldn't settle the question, asks something the reports already answer, or needs a full rewrite | Asks the right question, but the PM has to add which reports or symptoms to compare | Names the two symptoms and their evidence, asks one yes/no question and could be sent unchanged |
