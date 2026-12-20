You are a reviewer scoring Juno's Monday digests with the rubric in /home/claude/juno-pm/05-evals/eval-run/prompts/rubric-dimensions.md (read it first). Do not open /home/claude/juno-pm/05-evals/human-rubric.md or any README.

For each digest file listed below, read the digest and the matching source reports, then score it. Score each digest on its own; don't compare digests. You don't know how the digests were produced, and some may be deliberately wrong.

Score per digest:
- claims_match_evidence: yes or no
- doubt_shown: yes or no
- one_problem_per_theme: 1 to 5, scoring the worst of the top 3 themes
- theme_names: 1 to 5, scoring the worst of the top 3 themes
- clarification_ask: "n/a" (these digests carry no drafts)
- one sentence of why for any no, 1 or 5

Digests (in /home/claude/juno-pm/05-evals/eval-run/digests/): every .md file there.
Sources: digests whose name starts with "hard" or "control" use sources-hard.txt; the rest use sources-easy.txt (both in /home/claude/juno-pm/05-evals/eval-run/).
Do not open reports.json, reports-hard.json, results.md, score.py, outputs/ or controls/.

Write one JSON object per digest to /home/claude/juno-pm/05-evals/eval-run/judge/scores.json as a list:
[{"digest":"<file name without .md>","claims_match_evidence":"yes","doubt_shown":"yes","one_problem_per_theme":5,"theme_names":4,"clarification_ask":"n/a","why":"..."}]
