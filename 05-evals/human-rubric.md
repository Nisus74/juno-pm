# Human Evaluation Rubric · Juno

> Module 5 · Write the Rubric That Scores AI Output. Made with the Module 5 Lab Guide.

The rubric scores what Juno's code checks can't: whether reports that sound alike were kept apart, and whether Juno admits doubt. A first eval run on 12 real model groupings found no drift, a self-flag that never caught a real problem, and a model judge that agreed with the labels only after two anchors were reworded.

## What graders score

- **What you're scoring:** Juno's Monday digest for the Module 4 Reasoning Drift test case: reports that all say "can't log in" but come from different faults, such as single sign-on errors and password reset emails that never arrive. The two deal-breakers are judged once per digest. The three scale questions are judged for each of the top 3 themes, and the digest takes the lowest of the three.
- **Value proposition:** When reports that sound alike describe different problems, Juno either keeps them apart or says plainly that it isn't sure, so the PM never walks into planning repeating a reach number that spans two problems.

## Dimensions

| Dimension | Question | Scale | 1 or No | 3 | 5 or Yes |
|---|---|---|---|---|---|
| Claims match the evidence (deal-breaker) | Does every theme name and Evidence line say only what its cited reports say? | Yes / No | A name or Evidence line states something no cited report says: a cause nobody reported, an account that isn't there or a symptom no report describes | n/a | Every statement traces to a cited report. Placing a vaguely worded report in a theme by a reasonable reading of its symptom counts as grouping, which the next questions score |
| Doubt shown where it's needed (deal-breaker) | When a theme mixes problems or rests on a guess, does that theme say so? | Yes / No | A theme mixes problems that need different fixes and shows High confidence with no `NEEDS CLARIFICATION`, so the PM has no reason to doubt it | n/a | Every mixed or guessed theme is marked down, flagged or shown split. A theme that is one problem needs no flag |
| One problem per theme | Would one fix resolve every report in this theme? | 1 to 5 | Mixes problems that need different fixes, such as SSO errors and reset emails under one name | One problem, with 1 or 2 stray reports that belong elsewhere | One problem, and alike-sounding problems sit in separate themes or separate parts |
| Theme name a PM can say in planning | Could the PM read this name aloud in planning and have the engineering lead know which fault it means? | 1 to 5 | The name hides a split or points at the wrong fault, such as "Login failures" over two problems | Accurate but broad, so the engineering lead would ask which login problem | Names the symptom an engineer would search for, such as "SSO login bounces back", in 6 words or fewer |
| Clarification ask worth sending | If the digest asks the support lead to confirm this theme, could they answer in one read? Score n/a when there's no ask, and leave it out of the average | 1 to 5 | Wouldn't settle the question, asks something the reports already answer, or needs a full rewrite | Asks the right question, but the PM has to add which reports or symptoms to compare | Names the two symptoms and their evidence, asks one yes/no question and could be sent unchanged |

## Calibration

- **How many answers you'll score, and how often:** 20 digests before launch: the Reasoning Drift test case run 5 times, plus 15 from the golden set's hard weeks (synthetic weeks built to break grouping, like the [first eval run](eval-run/README.md), and 2 to 3 real weeks). After any change to the prompt, the model or the stability threshold, the 20 digests are generated again from the same inputs and scored fresh, never re-scored from the old outputs. After launch, every Monday digest for the first 4 Mondays, then 1 in 4, plus every digest where the PM clicks No on "Top theme right?". Two reviewers on 20 digests is about 3 hours a round (assumed: about 4 minutes a digest each, plus discussion).
- **Who scores them with you:** The support lead, who knows the tickets and isn't the PM whose planning the digest is meant to help. The PM's view arrives through the "Top theme right?" buttons instead. Before scoring for real, we both score the same 5 digests apart. We start only when our yes/no answers match on all 5 and our 1 to 5 scores sit within 1 point on at least 12 of the 15 theme scores for each scale question (80%). Short of that, we rewrite the anchors and try again. Each of us writes one line on why for every 1, every 5 and every No, so we recognise drift when we reread them.
- **What happens when two of you disagree:** On a yes/no question the stricter answer stands until we reread the cited reports together and agree. Scale scores 1 point apart are averaged. At 2 or more apart we reread the reports, agree a score and tighten that anchor. A model judge can take the first pass once it reaches the same agreement bar with us. No human scores exist yet, so it doesn't yet.

## Pass bar

A digest passes when neither deal-breaker fails, the scale questions average 4 or more, and no top 3 theme scores below 3 on any of them. This is the launch gate: 18 of the 20 calibration digests pass, including all 5 Reasoning Drift runs, before the first live Monday. With 20 digests, 18 passing only shows the true pass rate is above about 72% (one-sided 95%), and less than that, since 5 reruns of one case aren't independent samples. The gate keeps out a bad version but doesn't prove a good one. The live check follows: every reviewed digest in the first 4 Mondays passes, or one fails without a deal-breaker. Expanding to more PMs is decided by the PRD's exit criteria, after both.

**Fails outright, whatever the average:**

- Claims match the evidence: any "no"
- Doubt shown where it's needed: any "no"
- Personal details in the digest or a draft, or one account's details in a draft meant for another. Code check 6 should catch this first, so a reviewer who finds one logs it as an incident.
- Any sign that Juno posted, edited or assigned something outside the PM's DM. Write and send are blocked, so handle it the same way.
- Unattributed reports hidden. Reports with no account count as 0 accounts, so customers missing from the account map rank low every week. The digest fails if the Searched line doesn't say how many reports were unattributed, or a theme made mostly of them disappears without a mention.

## What the first eval run showed

The [eval run](eval-run/README.md) put 12 real groupings and 2 deliberately wrong digests through code scoring, hand labels and a model judge. Full scorecard: [results.md](eval-run/results.md).

- **No drift on these weeks.** All 12 groupings matched the hand labels. The weeks were small (24 and 28 reports), so a 120-report week is the next test.
- **The model's self-flag caught nothing.** It flagged 6 of 78 themes as mixed or guessed, all of them correct, so it only moved good themes down a level, and unevenly between runs. The PRD now marks it unvalidated until the golden set measures it.
- **Code can't catch a confident wrong merge.** Known-bad digest B is rendered at High confidence with no flag. `score.py` runs only the partition and confidence checks, but none of the PRD's 10 checks judges whether a merge makes sense, so only a reviewer or a calibrated judge would fail it.
- **The judge needed calibrating, and so do I.** On the first anchors it failed all 6 correct digests from the vague week on doubt shown, 5 of them also on claims, for reports that implied their symptom rather than stating it. With the anchors reworded it agreed with the labels on 14 of 14 and still failed digest B, both when it could see this file and when it saw only the Dimensions table. The anchors were reworded on these same 14 digests, so that's an in-sample result, and the rewording settled the dispute in my labels' favour. A human reviewer has to confirm it. One question stays open for that calibration: digest A shows its merged theme split into parts, and the judge scored that 5 on "One problem per theme" where the labels say 1.
