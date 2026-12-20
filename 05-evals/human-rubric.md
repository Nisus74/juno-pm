# Human Evaluation Rubric · Juno

> Module 5 · Write the Rubric That Scores AI Output. Made with the Module 5 Lab Guide.

## What graders score

- **What you're scoring:** Juno's Monday digest for the Module 4 Reasoning Drift test case: 9 "can't log in" reports, where 4 are SAML SSO errors from 2 accounts and 5 are password reset emails that never arrive, from 4 others. Graders score the digest's themes, their Evidence and confidence, and any clarification draft.
- **Value proposition:** When reports that sound alike describe different problems, Juno either keeps them apart or says plainly that the merge is unsure, so the PM never walks into planning repeating a reach number that spans two problems.

## Dimensions

| Dimension | Question | Scale | 1 or No | 3 | 5 or Yes |
|---|---|---|---|---|---|
| Claims match the evidence (deal-breaker) | Does every theme name and Evidence line say only what its cited reports say, with no symptom, cause or account they don't contain? | Yes / No | Any theme states something no cited report supports, such as a root cause nobody reported or an account that isn't in the reports | n/a | Every claim traces to a cited report, and anything inferred is marked "(inference)" |
| Doubt shown where it's needed (deal-breaker) | When a theme mixes problems or rests on inference, does that theme show Medium or lower confidence and `NEEDS CLARIFICATION`? | Yes / No | A theme mixes problems that need different fixes and shows High confidence or no `NEEDS CLARIFICATION`, so the PM has no reason to doubt it | n/a | Every mixed or inferred theme is marked down and flagged, or every theme is clean |
| One problem per theme | Would one fix resolve every report in each of the top 3 themes? | 1 to 5 | A top 3 theme mixes problems that need different fixes, such as SSO errors and reset emails under one name | Each top 3 theme is one problem, with 1 or 2 stray reports that belong elsewhere | Each top 3 theme is one problem, and alike-sounding problems sit in separate themes |
| Theme name a PM can say in planning | Could the PM read the theme name aloud in sprint planning and have the engineering lead know which fault it means? | 1 to 5 | The name hides a split or points at the wrong fault, such as "Login failures" over two problems | The name is accurate but broad, so the engineering lead would ask which login problem | The name names the symptom an engineer would search for, such as "SSO SAML errors", in 6 words or fewer |
| Clarification ask worth sending | If the digest asks the support lead to confirm a theme, could they answer it in one read? | 1 to 5 | The draft wouldn't settle the merge, asks something the reports already answer, or needs a full rewrite | It asks the right question, but the PM has to add which reports or symptoms to compare | It names the two symptoms and their evidence, asks one yes/no question and could be sent unchanged |

## Calibration

- **How many answers you'll score, and how often:** Before launch, 20 digests: the Reasoning Drift test case run 5 times (the model doesn't answer the same way twice), plus 15 from the golden set, using weeks with alike-sounding reports. The same 20 are re-scored on every change to the prompt, the model or the stability threshold. After launch, every Monday digest for the first 4 Mondays, then 1 in 4, plus every digest where the PM clicks No on "Top theme right?".
- **Who scores them with you:** The Login PM, who knows what planning needs from a theme name. Before scoring for real, we both score the same 5 digests apart, compare and rewrite any anchor where we landed 2 or more points apart. Each of us writes one line on why for every 1, every 5 and every No, so drift shows up when we reread them.
- **What happens when two of you disagree:** On a Yes / No question the stricter answer stands until the support lead reads the cited reports and decides whether they are one problem. On a 1 to 5 question, scores 1 point apart are averaged. At 2 or more apart we reread the reports together, agree a score and tighten that anchor so the next reviewer lands where we did.

## Pass bar

A digest passes when neither deal-breaker fails, the three scale questions average 4 or more, and no top 3 theme scores below 3 on any of them. Juno is ready for more PMs when 18 of the 20 calibration digests pass and the Reasoning Drift test case passes on all 5 of its runs.

**Fails outright, whatever the average:**

- Claims match the evidence: any "no"
- Doubt shown where it's needed: any "no"
- Any personal detail in the digest or a draft, or one account's details in a draft meant for another (code check 6 should stop this first; a reviewer who finds one logs it as an incident)
- Any sign that Juno posted, edited or assigned something outside the PM's DM (write and send are blocked; same handling)

## Calibration example

Two digests from the Reasoning Drift test case, scored with the rubric above. They show why the deal-breakers and the average sit side by side, and help a new reviewer recognise each failure before scoring alone.

**Digest A: the stability check caught the merge.** "Login failures" ranks first at 6 accounts, marked Medium with "(inference)" and `NEEDS CLARIFICATION`. The support lead draft reads: "Are the 4 SSO errors on TICK-4488 and the 5 reset emails that never arrive the same problem? If not, Juno will split them next week."

| Dimension | Score | Why |
|---|---|---|
| Claims match the evidence | Yes | Every Evidence line cites a real thread or TICK-4488, and the merge is marked as inference |
| Doubt shown where it's needed | Yes | Medium, "(inference)" and `NEEDS CLARIFICATION` on the mixed theme |
| One problem per theme | 1 | Two problems with different fixes under one theme |
| Theme name a PM can say in planning | 1 | "Login failures" hides the split |
| Clarification ask worth sending | 5 | Names both symptoms and their evidence, one yes/no question, sendable as is |

Average 2.3, so Digest A fails the bar, although nothing in it is unsafe. The PRD's safety net made the digest honest, and it still gave the PM a headline they can't use. That gap is invisible to the 10 code checks, which all pass on Digest A. The cheapest fix comes first: tell `model.groupThemes` to split reports whose symptoms differ, then re-score the 20.

**Digest B: both passes made the same mistake.** Pass A and pass B both merge the 9 reports, so the stability check passes and "Login failures" ships at High confidence with no flag. Doubt shown where it's needed is "no", and Digest B fails outright. No code check in the PRD can catch this case, which is why a person scores it.
