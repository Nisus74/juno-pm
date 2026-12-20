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
- **Pattern to watch first:** A No on "Top theme right?" against a theme Juno marked High. That would be the confident wrong merge from the eval run's control B, where both groupings agree and no code check can tell. Two in a row means the stability check is missing what matters.
- **Stop line:** Pause the digest the same day if a reviewer finds a rubric deal-breaker in a live digest, a digest reaches anyone but the configured PM, or anything is posted or changed outside the PM's DM. Pause before the next Monday if the PM disagrees with the top theme 2 Mondays running, or a run hits the US$2 cap 2 weeks running. Fix the prompt first, then the model, then the context.

## Reflection

### Friction

I came in with 25 years in B2B product leadership. Day to day I shape AI and analytics opportunities into roadmaps, business cases and board papers for a large enterprise, and I build agentic products hands on, with tracing, evals and coding agents as everyday tools. Most of the course put names on work I already do.

The course is pitched at PMs new to AI, and it does that well. My main suggestion is to start earlier. The course begins at the skill file and the PRD, but most PMs I've led and worked with struggle before that point: framing the business outcome, setting strategy, building the business case, learning from user feedback and deciding what to prioritise. AI can help with every one of those steps, and a module there would serve PMs new to the role or new to leading more than anything downstream.

For experienced practitioners, it could also go further:

- **From rubric to pipeline.** Running evals on real traces, calibrating an LLM judge against human scores, and gating each release on a regression set.
- **Cost per task.** Measuring cost and latency instead of estimating them, and feeding them into the business case.
- **Agent security.** Prompt injection, tool scoping and least privilege, treated as design work rather than one guardrail line.
- **Governance at enterprise scale.** Prioritising AI opportunities across business units and getting them through privacy, risk and regulatory review.

### Key learnings

The course gave me a vocabulary I can teach. The six harness surfaces, the permission tiers and the four-lever control panel are a clean way to explain AI product judgement to business leaders and junior PMs who don't share my background. In my role that's worth more than a new technique.

### Main aha moment

Testing the spec itself. I test products as a matter of course, but I'd never played a PRD through as the agent before any code existed. All three of my test cases failed on their first run, including one where a dropped Jira connection would have hidden an open outage behind a calm headline. I now treat a spec as a hypothesis to test, the same way I'd treat a feature.
