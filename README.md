# Juno PM, by Travis Polland

> Juno reads last week's customer signal in Slack and Jira and hands RocketShip's Login PM a ranked, cited digest by 9am Monday, so sprint planning starts from evidence instead of a skim.

Travis Polland · cohort · 20-Nov-2026

This repo is my final project for the **AI Product Management Certification**. Each module's artifact lives in its own folder.

**How to use this template:** click **Use this template → Create a new repository**, name it `juno-pm`, and commit one module's artifact per session. In Module 6, the **Final Project Deliverables Builder** reads these files and turns them into your final presentation.

## What I'd tell the next cohort

Each of these comes from something that happened in this repo, with the evidence linked.

1. **Test the PRD before anyone writes code.** Handing a fresh session only the PRD and asking it to play the agent found gaps in all three Module 4 cases on their first run, including an open outage the digest would have hidden. Fixing them took four rounds. [Module 4](04-agentic-workflows/agent-control-panel.md#how-these-were-tested)
2. **Write the rubric before you trust a pass.** My second test round passed Reasoning Drift. The rubric I wrote next scored the same digest a fail, because the test had only checked the PRD against my own expectation. [Module 4](04-agentic-workflows/agent-control-panel.md#how-these-were-tested)
3. **Measure real output, because it will surprise you.** In 12 real groupings the model never made the merge I'd spent two modules guarding against. It did flag correct themes as guesses at random, which would have made confidence flip week to week. [Eval run](05-evals/eval-run/README.md)
4. **Keep numbers out of the model, and judgement out of the code.** Code writes every count Juno shows, so the numbers can be checked. But a known-bad digest that merges two problems passes all 10 code checks, so a person still has to score the merges. [Eval run](05-evals/eval-run/README.md)
5. **Calibrate a model judge like a new reviewer.** Mine agreed with my labels on 8 of 14 digests, then 14 of 14 after I reworded two anchors. I wrote the labels too, so that second number still needs a human to confirm it. [Rubric](05-evals/human-rubric.md#what-the-first-eval-run-showed)
6. **Get a sceptical review and expect it to sting.** Two independent reviews scored the Module 4 to 6 work 31 and 30 out of 50, mostly for claims that ran ahead of the evidence. Almost every fix they asked for was about honesty: labelling what was measured, what was a walkthrough and what was assumed.

---

## Module artifacts

### M1 · Save a Prompt as a Reusable Skill
- **Skill file**, [`01-prompting/skill-file.md`](01-prompting/skill-file.md)

### M2 · Prototype the Idea Worth Building
- **Prototype**, [`02-prototype/prototype.md`](02-prototype/prototype.md). Link, what it demonstrates, and debrief.

### M3 · Write an AI PRD Engineers Can Build from
- **AI PRD**, [`03-harness-prd/prd.md`](03-harness-prd/prd.md)

### M4 · Decide When an Agent Acts on Its Own
- **Agent Control Panel**, [`04-agentic-workflows/agent-control-panel.md`](04-agentic-workflows/agent-control-panel.md). The lab, in class.

### M5 · Write the Rubric That Scores AI Output
- **Human eval rubric**, [`05-evals/human-rubric.md`](05-evals/human-rubric.md). The lab, in class.

### M6 · Prove the AI Feature Is Worth Keeping
- **Final presentation**, `final-presentation.html`. Built in the **Final Project Deliverables Builder** from the files above, then committed here. Submit this repo's URL and the presentation (its GitHub Pages link or the file) on the learning platform.
- **Builder inputs**, [`06-final/builder-inputs.md`](06-final/builder-inputs.md). Cover, metrics plan and reflection, ready to paste into the builder.

---

## Repo structure

```
juno-pm/
├── README.md                          ← this overview
├── final-presentation.html            ← M6: final presentation, from the builder
├── 01-prompting/
│   └── skill-file.md                  ← M1: Juno's skill file (Role/Task/Constraints/Format)
├── 02-prototype/
│   └── prototype.md                   ← M2: prototype link + debrief
├── 03-harness-prd/
│   └── prd.md                         ← M3: AI PRD specifying all six harness surfaces
├── 04-agentic-workflows/
│   └── agent-control-panel.md         ← M4: Agent Control Panel
├── 05-evals/
│   ├── human-rubric.md                ← M5 lab: human eval rubric
│   └── eval-run/                      ← M5: first eval run (real groupings, scorer, judge)
└── 06-final/
    └── builder-inputs.md              ← M6: metrics plan and reflection for the builder
```

---

_Certification submission, AI Product Management Certification._
