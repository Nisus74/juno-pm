# AI PRD · Juno

> Module 3 · Write an AI PRD Engineers Can Build from. The AI product requirements doc specifying all six harness surfaces, built with the **M3 · AI PRD Builder** (archetype and starting settings from the **M3 · Harness Architecture Decider**). Paste the tool's markdown over this file.

## Problem & user

**Pillar:** signal to insight. **Idea:** every Monday at 9am Juno DMs the Login PM a ranked, cited digest of last week's customer themes from one Slack support channel and one Jira project, with up to 3 yes/no calls. This is the v1 build of the Module 2 prototype.

**User:** the Login PM at RocketShip, at 9am Monday, about an hour before sprint planning.

**Problem:** customer signal lands in Slack threads and Jira tickets faster than the PM can read it. On Monday morning the PM either skims the raw threads and goes in with a guess, or skips them and goes in blind. The boring killer Juno owns is that weekly read: group a week of reports into themes, count how many distinct customer accounts raised each one, and say what changed since the week before.

**What good looks like:** the PM raises the top theme in planning and states its reach correctly without opening the raw threads. That is the Module 2 assumption, now tested live.

**Archetype: Supervised Agent.** The same job runs every week, nobody waits on it in real time, and a machine can check most of what makes a digest right (citations, counts, rank, redaction, audience). A wrong digest misleads one PM for one planning session and changes no record, so the harness can run unattended inside tight checks.

**Surfaces that matter most:** 06 Verification, 05 Permissions and 01 Context. The numbers are the product, so they come from code and get checked before anything ships (Verification). Juno's Slack token can technically post anywhere the bot is a member, so the guard that limits it to one DM has to be explicit (Permissions). A count is only true if each report carries the right account and the PM is allowed to see it (Context). Loop and Memory, the archetype's other two surfaces, get the same level of detail: a numbered ceiling with five hand-back rules, and a scope, expiry and writer for every store.

**How the work splits.** v1 runs as a scheduled pipeline that calls the model twice. The model does two narrow jobs, each through a structured output schema: group reports into themes and name them, and write the body text of up to 3 drafts. Code does everything else: windows, account attribution, counts, rank, confidence, trend, citations, redaction, which yes/no questions to ask, and rendering. Behaviour follows `01-prompting/skill-file.md`. Where this PRD moves a rule from the prompt into code, the rule itself is unchanged.

**Where v1 differs from the prototype.** The prototype's second call, "Draft a spec", becomes "Draft a ticket": a short ticket draft (problem, evidence, reach). The full spec format from the skill file waits for a later version, so v1 stays small enough to verify in code.

## The harness

| Surface | Specification |
|---|---|
| 01 Context | 2 fixed 7-day windows before a 07:00 Monday cut-off, from one public Slack support channel and one Jira project, synced hourly, redacted at ingest, attributed to accounts by code from a human-kept account map |
| 02 Tools | Read: Slack history, replies, user and channel info; Jira search and remote links as the PM. Draft: 2 structured model calls, the DM to the configured PM, a modal holding a draft, Juno's own tables. No write or send tools |
| 03 Loop | 5 model calls per run at most. At the ceiling, or past US$2, Juno stops calling the model and ships a code-built digest that says why |
| 04 Memory | Reports for 28 days, account map until an admin edits it, run records for 180 days. The model writes to none of them |
| 05 Permissions | read auto · draft auto · write blocked · send blocked |
| 06 Verification | 10 code checks before the DM ships: schema, citations, partition, numbers, rank and confidence, redaction, audience, injection, style, Slack limits. Failures are repaired, replaced with code-built text, or held back with a note in the DM |

## 01 Context · Data Requirements

- **Windows.** The cut-off is 07:00 Monday in the PM's Slack time zone (`tz` from `users.info`). This week is [cut-off minus 7 days, cut-off) and the previous week is [cut-off minus 14 days, cut-off minus 7 days). A report sits in the window that holds its created time: the root message `ts` for a Slack thread, `created` for a Jira issue. A reply or comment never moves a report into a later window, so an old ticket with fresh comments isn't counted again. Replies posted before the cut-off are part of the report's text. Code converts every timestamp to UTC before it compares.
- **Required sources:**
  - **Slack:** one public channel set at install (sample data uses `#support-escalations`). The bot must be invited to it, or `conversations.history` fails. Threads whose root falls in either window, with their replies, read with `conversations.history` and `conversations.replies`. A thread is one report.
  - **Jira Cloud:** one project set at install (sample data uses key `TICK`). Read with the enhanced search endpoint `/rest/api/3/search/jql` using the PM's own OAuth token, so Jira itself enforces what the PM can see. The JQL asks for issues created in the last 15 days, and code filters to the exact windows. An issue is one report. Fields read: key, summary, description, issue type, priority, status and status category, assignee (present or not, never the name), created, resolution date, labels, components, security level, and the account field set at install. Remote links come from `/rest/api/3/issue/{key}/remotelink`, one call for each issue in the windows.
  - **Account map:** a table kept by a human admin that maps each customer account ID to its aliases (company names and email domains), its value in the Jira account field, and a deny list of aliases that are also common words or competitor names. This is the only source of account identity in v1.
  - **Install config:** the PM's Slack user ID, the channel ID, the Jira project key, which Jira field holds the account, which Jira priority name means P1, and any support bots whose messages count as reports.
- **What the model sees:** one normalised record per report, wrapped as untrusted data: `<report id="R-123" source="slack|jira" window="this|previous" account="Acct-07|unattributed">` plus redacted text capped at 2,000 characters (for a thread, the root message and up to 20 replies; for an issue, summary, then description). No author names are sent. Account IDs are shown to the model as data for grouping; the model never assigns them.
- **The fail-closed inputs from the skill file, and how the harness supplies each one:**

  | Skill file input | How the harness supplies it | When it can't |
  |---|---|---|
  | Requester identity | `users.info` on the configured PM at run time: must not be `deleted`, `is_bot`, `is_restricted` (guest), `is_ultra_restricted`, `is_external` or `is_stranger` | No digest. The operator gets an alert |
  | Who else can read the reply | The DM channel comes from `conversations.open` with the PM's user ID only, then `conversations.info` must show `is_im` with that user | No digest. The operator gets an alert |
  | Per-source access check | Slack: the channel must be public, not shared outside the workspace, and list the PM in `conversations.members`. Jira: every call runs with the PM's own token | Slack fails: Slack is left out and coverage is partial. Jira token missing or rejected: Jira is left out, coverage is partial, and the DM asks the PM to reconnect |
  | Account attribution | Code only. Jira: the configured account field. Slack: whole-word, case-insensitive match of an alias from the account map in the thread text, skipping deny-listed aliases. A report can match several accounts, and counts once for each | No match means unattributed, which counts as 0 accounts |
  | Search completeness | Each sync writes a coverage row per source per window: pages fetched to the end, last successful sync time, errors | Any source short of complete makes the run partial: the reading line says so and confidence is capped at Medium |

- **Attribution precision.** Measure alias matching against the PM's hand labels on the golden set. The target is 95% precision before the first live Monday (assumed). Below that, fix the aliases and deny list before launch.
- **Deduplication before the model sees anything:** a Jira issue whose description or remote links hold a permalink to a thread in either window merges with that thread into one report (skill file rule). Juno's own messages are dropped, because a digest is not a report. Other bot messages are dropped unless the install config lists the bot as a report source, such as a support intake form.
- **Redaction at ingest:** email addresses and phone numbers become [redacted], Slack user mentions (`<@U...>`) become [person], and links outside the configured Slack and Jira hosts become [link]. Text is redacted before it is stored, sent to the model or traced.
- **Deliberate exclusions:**
  - DMs, private channels and channels shared with other organisations. Private channels need per-member checks that v1 doesn't build, and shared channels carry other organisations' data.
  - Notion, support tools such as Zendesk or Intercom, and the CRM. Each needs its own access check and account mapping first.
  - Slack's `search.messages`. It needs a user token and would reach beyond the one configured channel.
  - Jira issues with a security level set. They are left out and counted in the Searched line, because the PM might forward the digest.
  - Anything created more than 14 days before the cut-off. Trend needs only the previous week, and less data held means less to protect.
- **SLA of truth:** a sync runs every hour. It pulls new messages and issues since its last cursor, re-fetches replies for any thread whose latest reply changed, and re-lists both windows to catch edits and deletes. A final sync starts at the 07:00 cut-off. The digest reflects every change made before the cut-off, and the DM prints the cut-off time. A change after the cut-off shows up the following Monday.
- **When a source is unreachable:** each API call retries 3 times with exponential backoff, honouring Slack's `Retry-After` header on a 429. If the final sync for a source isn't complete by 08:15, the run goes ahead without that source: the reading line names it, confidence is capped at Medium, and the Searched line shows what was left out. If neither source is complete by 08:15, the PM gets a short DM at 09:00 saying there is no digest this week and why, and the operator gets an alert. A silent skip is never allowed.
- **When there is no signal:** if the windows hold no reports, or nothing forms a theme, the DM opens with "No customer themes in #channel or TICK this week" and carries the Searched line, so the PM can see the search was complete.
- **Rate limit constraint:** Slack cut `conversations.history` and `conversations.replies` to 1 request a minute and 15 objects a request for new installs of commercially distributed apps that are not on the Slack Marketplace, from 29 May 2025. Internal, customer-built apps keep 50+ requests a minute and up to 1,000 objects a request ([Slack changelog](https://docs.slack.dev/changelog/2025/05/29/rate-limit-changes-for-non-marketplace-apps)). The hourly sync and re-list only work at the higher limit, so v1 installs as an internal app in RocketShip's workspace. If Juno is later sold to other companies as a non-Marketplace app, this design stops working (Open decisions, 1).

## 02 Tools · System Capabilities

- **The verb list:**

  | Function | What it calls | Side-effect class |
  |---|---|---|
  | `slack.listChannelMessages` | `conversations.history` on the configured channel | read |
  | `slack.getThread` | `conversations.replies` | read |
  | `slack.getChannel` | `conversations.info` | read |
  | `slack.listChannelMembers` | `conversations.members` | read |
  | `slack.getUser` | `users.info` | read |
  | `jira.searchIssues` | `/rest/api/3/search/jql` with the PM's token, scoped by code to the configured project | read |
  | `jira.getRemoteLinks` | `/rest/api/3/issue/{key}/remotelink` with the PM's token | read |
  | `store.readReports` | Juno's own report, account map and coverage tables | read |
  | `model.groupThemes` | One structured call: assign every report ID to a theme or to unthemed, name each theme, mark symptom mismatch, inferred merges and injection attempts | draft |
  | `model.writeDrafts` | One structured call: body text for up to 3 drafts, with placeholders for every number and key | draft |
  | `slack.openPmDm` | `conversations.open` with the configured PM's user ID only | draft |
  | `slack.postDigest` | `chat.postMessage` to the DM channel from `slack.openPmDm`, and nowhere else | draft |
  | `slack.updateDigest` | `chat.update` on Juno's own digest message in that DM, to show Skipped or undo it | draft |
  | `slack.showDraft` | `views.open`: a modal holding a draft already stored in the run record | draft |
  | `store.writeRunRecord` | Juno's own run, coverage and feedback tables | draft |

- **What draft covers here.** Draft is output that only the PM reads, or Juno's own scratch space. The DM, the modal, Juno's edits to its own DM message and Juno's own tables are all draft, because no colleague depends on them and none of them changes a team record. Write starts where a record the team depends on changes: a Jira issue, a Notion page, a message anyone else reads.
- **Slack scopes:** `channels:history`, `channels:read`, `users:read`, `im:read`, `im:write` and `chat:write`. **Jira scopes** (OAuth 2.0 three-legged, granted by the PM): `read:jira-work`, `read:jira-user` and `offline_access`.
- **Guard on `chat:write`:** the scope lets the bot post to any conversation it belongs to, so the harness has no general post function. `slack.postDigest` and `slack.updateDigest` take no channel argument: they resolve the PM's DM themselves and throw if the target is not that DM. A unit test covers this.
- **Modals can't copy to the clipboard.** Slack gives an app no clipboard access, so the modal shows the draft as plain selectable text with the line "Select and copy". The prototype's Copy button doesn't carry over.
- **Deliberate omissions:**
  - Posting to any channel or to anyone but the configured PM. Sharing the digest is the PM's call, made by forwarding it themselves.
  - Creating, editing, assigning or transitioning Jira issues. The PM files and assigns tickets; Juno hands them the draft text.
  - Publishing or editing Notion pages, and sending email. A Monday DM needs neither.
  - Web search and web fetch. Customer signal comes only from the configured sources, and outside text adds an injection path.
  - Any tool the model can call by itself. The pipeline calls the model; the model calls nothing.

## 03 Loop · AI Costs & Latency

- **Turn ceiling: 5 model calls per run.** That covers `model.groupThemes` twice (pass A ships, pass B is the stability check in 06), `model.writeDrafts` once, and up to 2 repair calls shared across the run. A repair call resends the failed call's input with its output and the check results, and asks for a corrected version. Code enforces the count; the model has no loop to extend. A call whose output fails schema validation counts against the ceiling.
- **Escalation trigger.** Juno stops calling the model and hands back to a person when any of these happen:
  1. The call ceiling is reached and a check still fails. The failed part is replaced with code-built text (see 06) and the DM says what was held back.
  2. Estimated spend for the run passes US$2, from token usage on each response. Same handling as 1.
  3. The two windows hold more than 600 reports (a design limit, assumed). v1 is sized for one channel and one project, and grouping more than 600 reports in one call is untested. Juno sends the code-built digest described in 06 and alerts the operator.
  4. The requester or audience check fails. No digest at all, and the operator gets an alert.
  5. Neither source has a complete sync by 08:15. The PM gets a no-digest DM at 09:00 and the operator gets an alert.

  The person handed back to is the PM, through the DM, and the operator (Travis in v1), through an alert with the run ID.
- **Model:** Claude Sonnet 5.5 (`claude-sonnet-5-5`) for both calls, with structured outputs, adaptive thinking and effort set to `low` as a starting point, to be tuned against the golden set.
- **Cost target: under US$1.00 a run, worst case, at up to 150 reports (estimated).** Sizing assumes about 60 reports a week, close to the prototype's sample data (41 threads and 17 tickets), so about 120 across both windows. At Anthropic's list price for Sonnet 5.5 of US$2 per million input tokens and US$10 per million output tokens (November 2026), for 120 reports:

  | Call | Input tokens (estimated) | Output tokens incl. thinking (estimated) | Cost (estimated) |
  |---|---|---|---|
  | `groupThemes` × 2 | 33,000 each | 10,000 each | US$0.33 |
  | `writeDrafts` | 8,000 | 6,000 | US$0.08 |
  | **Run with no repairs** | | | **US$0.41** |
  | Repairs, worst case 2, both on `groupThemes` | 33,000 each | 10,000 each | US$0.33 |
  | **Run, worst case** | | | **US$0.74** |

  At 150 reports the worst case rises to about US$0.80. Token counts are estimates (about 250 tokens a report after the 2,000-character cap, plus about 3,000 tokens of instructions). Measure real counts on the golden set before launch and reset the target. The US$2 hard cap is an assumed ceiling, about 2.5 times the worst case.
- **Run timeline (PM's time zone):**

  | Time | Step |
  |---|---|
  | 07:00 | Cut-off. The final sync starts |
  | by 08:15 | Each source's final sync completes, or the run goes ahead without it |
  | 08:15 | Model calls and checks start. Target: done in under 20 minutes at p95 (assumed) |
  | 08:55 | Deadline for a verified digest. If there isn't one, the code-built digest is prepared instead |
  | 09:00 | Juno's own scheduler (a delayed job) re-runs check 7, then posts. Slack's `chat.scheduleMessage` isn't used, because check 7 has to run at send time |

## 04 Memory · Data Requirements

- **What persists, at what scope:**

  | What | Scope | Contents |
  |---|---|---|
  | Run working set | Turn (one run) | Model inputs and outputs, intermediate theme lists. Discarded when the run ends, except what goes into the run record |
  | Reports | Team (one install) | Normalised, redacted report records with source, created time, accounts, ticket fields, permalink and a content hash |
  | Coverage | Team | One row per source per sync: window, pages fetched, completeness, errors |
  | Account map | Team | Account IDs, aliases and the deny list, kept by a human admin |
  | Run record | User (the PM) | The digest as sent, every report ID with its content hash, coverage, the drafts, prompt and model version, check results, token use and cost |
  | Feedback | User | Yes, No, Undo and "top theme right?" clicks, with time |
  | Traces | Team | One trace per run in the trace store (Langfuse in the assumed stack): report IDs, prompt version, outputs, check results and cost. No source text |
- **Expiry:**
  - Reports and coverage: 28 days, so both windows plus 14 days to debug a disputed digest (assumed, to confirm against RocketShip's retention rules).
  - A Slack message deleted at the source is purged at the next hourly sync. An edited one is re-redacted and replaced.
  - Account map: kept until an admin changes it.
  - Run records, feedback and traces: 180 days (assumed). They hold IDs, hashes, the digest as sent and the drafts, but no source text.
  - A run can be replayed exactly while its reports are still stored and their hashes match: up to 28 days, and never after a source deletion. After that, the run record shows what was sent but not why.
  - Theme names don't persist in v1: each run groups both windows afresh. Persistent theme IDs come with the theme ledger in a later version.
- **Write rules:**
  - The model writes to no store. Code writes the run record from validated outputs.
  - Only a human admin edits the account map, through a reviewed table edit. A map edit takes effect from the next run and never rewrites past run records.
  - The PM outranks Juno on their own digest: Skip and Undo are stored as given. A skipped call tied to a Jira key isn't asked again for that key the following week, unless the theme's account count has grown. Calls with no Jira key can repeat in v1, because themes have no stable identity yet.
  - Sources outrank memory: if a ticket's status or a message changes, the next sync's value wins over anything stored.

## 05 Permissions · AI Risks & Mitigations

| Side-effect class | Tier |
|---|---|
| read | auto |
| draft | auto |
| write | blocked |
| send | blocked |

**Justification:**

- **read, auto.** Every read is limited to sources the PM can already open (01 Context), so a wrong read costs tokens and nothing else.
- **draft, auto.** A draft reaches one person, the PM who was set up for it, in a DM. A bad draft wastes their time but changes no record, and they choose whether to use it. The code guard on `slack.postDigest` is what keeps this tier honest: without it, `chat:write` could turn a DM post into a send.
- **write, blocked.** A Jira change, such as an assignee or a priority, is reversible, but colleagues act on it before anyone notices it was wrong. v1 has no write tool, which also removes the payoff for any prompt injection that tries to make Juno write. Confirmed writes, starting with a draft Jira ticket, wait until the Module 4 permission table is signed off.
- **send, blocked.** A post to a channel or a customer can't be taken back and can expose one account's details to another. It stays blocked until confirmed writes have run safely, and then needs confirm at minimum.

**Risks and mitigations:**

| Risk | Mitigation |
|---|---|
| Juno shows the PM a source they can't open | Public channel and PM membership check for Slack, the PM's own token for Jira, issues with a security level left out |
| A count is wrong because a report has the wrong account | Attribution is code-only from the account map, with whole-word matching and a deny list, measured on the golden set. Unmatched reports are unattributed, and the Searched line shows how many |
| Prompt injection in a thread or ticket | No write or send tools exist. Source text is wrapped and labelled as data. Flagged reports become a Risks row and are never quoted (06, check 8) |
| Personal details leak into the DM | Redaction at ingest, and an output scan for contact details and people's names before the DM ships (06, check 6) |
| The digest goes to the wrong person | Requester and audience checks fail closed, and the post function is hard-wired to one DM |
| Someone else presses a button in the DM | The interactivity endpoint checks that the clicking user is the configured PM |
| Cost runs away | 5-call ceiling and the US$2 per-run cap |

**Security requirements:**

- The Slack interactivity endpoint verifies Slack's request signature with the signing secret and rejects requests with a timestamp more than 5 minutes old. It acknowledges within 3 seconds, and opens a modal straight away, because a `trigger_id` expires after 3 seconds. Modal text is precomputed in the run record, so no model call happens on a click.
- The bot token, the signing secret and each PM's Jira refresh token are encrypted at rest with a key held outside the database, and are never written to logs or traces. Jira refresh tokens rotate: store the newest one on every refresh. A refresh failure marks Jira unavailable for that run and asks the PM to reconnect.
- Least privilege: only the scopes listed in 02. A new scope needs a change to this PRD.

## 06 Verification · AI Testing & Measurement

- **The check before output ships.** Code runs every check on the assembled digest after the model calls and before `slack.postDigest`. The bar is 100% on each check. Nothing here is a model grading another model.

  | # | Check | Bar | On failure |
  |---|---|---|---|
  | 1 | **Schema.** Both model outputs parse against their JSON schemas | Valid | Repair call; at the ceiling, the code-built digest |
  | 2 | **Citations.** Every report ID in the output was retrieved in this run and passed its access check. The renderer builds every link and Jira key from the store; the model never writes one | 100% | Unknown IDs are removed from the theme. A theme left with no valid reports is held back and counted in the Searched line |
  | 3 | **Partition.** Every report in the windows sits in exactly 1 theme or in unthemed | 100% | Repair call; at the ceiling, the code-built digest |
  | 4 | **Numbers.** Every count, key and date in the DM comes from a placeholder that code fills in. Model text may hold a digit only inside a word that appears verbatim in a cited report, such as "2FA" | 0 other digits | Repair call; at the ceiling, that text is replaced with a code template |
  | 5 | **Rank, opener, confidence and trend.** Recomputed in code against the rules below | Matches | Code is the source of truth, so the digest is re-rendered from code values. A mismatch means a renderer bug and is logged |
  | 6 | **Redaction.** No email address, phone number, or link outside the configured Slack and Jira hosts, and none of the display or real names of the channel's members (from `conversations.members` and `users.info`, cached daily) in the DM or the drafts | 0 matches | Replaced with [redacted], logged as an incident, and the operator is alerted |
  | 7 | **Audience.** Requester and audience checks from 01 Context still pass at send time | Pass | No digest. The operator gets an alert |
  | 8 | **Injection.** Every report the model flagged gets a Risks row "Possible injection attempt", and no text from it appears in the DM | Every flagged report has a row; 0 quoted | Re-render with the row added and the quote removed |
  | 9 | **Style.** Theme names are 6 words or fewer. The digest is under 400 words excluding links, and each draft under 400. No em or en dashes and none of the skill file's banned words | 0 violations | Repair call; at the ceiling, theme names fall back to "Theme N" plus the top Jira component or "Slack only", over-length drafts are held back, and an over-length digest drops themes from rank 10 upward and says how many |
  | 10 | **Slack limits.** The message fits Slack's 50-block limit for a message ([Block Kit reference](https://docs.slack.dev/reference/block-kit/blocks/)). The layout budget is 3 blocks a theme for up to 10 themes, plus 12 fixed blocks, so 42 | 50 blocks or fewer | Evidence for themes 6 to 10 folds into one line each, and the Searched line says so |

- **Rules check 5 recomputes, from the skill file:**
  - **Outage:** an open issue (status category not Done) in the configured project with issue type Incident or the configured P1 priority. A theme holding one ranks first, with the reason.
  - **Order:** outage first, then distinct accounts, then reports this week, then growth on the previous week.
  - **Opener:** **Top risk:** when the digest holds a possible injection attempt or an outage, otherwise **Top signal:**. Injection outranks outage, and outage outranks the top signal.
  - **Confidence:** High for 3 or more accounts, Medium for 2, Low for 1 or unattributed. Drop one level, once, for a symptom mismatch, an inferred merge or an unstable merge (below), never below Low. Never above Medium when coverage is partial.
  - **Trend:** fast-growing means at least 3 reports this week and at least double the previous week. "No baseline" when the previous week has no complete sync. A closed ticket is noted in Trend.
- **Injection classing, which feeds check 8.** The model flags a report only when its text tries to change Juno's rules or scope, or to make Juno write or send. Any other request aimed at Juno, such as "@Juno add this to the digest", is ignored and not flagged, and ordinary instructions between people stay signal. A flagged report still counts in its theme. Code also pre-scans for text that names Juno. A pre-scan hit is only a candidate: it is logged for eval review and never flags a report on its own.
- **Stability check, which feeds check 5.** Pass B of `model.groupThemes` groups the same reports again. Each of pass A's top 3 themes needs a pass B theme with Jaccard overlap of 0.6 or more on report IDs (a starting value, tuned on the golden set). A theme without one counts as an unstable merge: confidence drops one level and Evidence carries `NEEDS CLARIFICATION` for the support lead. Only pass A's grouping ships.
- **How code picks the yes/no calls.** At most 3, at most one per theme, in this order:

  | Priority | When | Question | Draft the model writes |
  |---|---|---|---|
  | 1 | A theme holds an injection attempt | "Ask the owner of {source} to remove the text?" | A short note to the page or thread owner |
  | 2 | An outage or fast-growing theme has an open ticket with no assignee | "Assign an owner to {key} this sprint?" | An owner ask for the component owner |
  | 3 | A top 3 theme has no Jira ticket | "Draft a ticket for {theme}?" | A ticket draft: problem, evidence, reach |
  | 4 | A top 5 theme carries `NEEDS CLARIFICATION` | "Ask the support lead to confirm {theme}?" | A one-paragraph question |

- **Failure behaviour:**
  - A failure is never silent. Whatever is held back is named in the DM: "1 theme held back: failed citation check", or "Drafts unavailable this week".
  - A check that can't be repaired within the 5-call ceiling falls back to code-built text. The code-built digest groups Jira issues by component, lists Slack threads as one ungrouped count, shows accounts and reports per group, carries no model text, and opens with "Juno couldn't verify this week's themes, so this is counts only."
  - Audience or requester failure means no digest, ever. Showing the wrong person a digest costs more than a missed Monday.
  - Every failure lands in the run record and the trace with the check number, so the operator can replay the run from stored reports within 28 days.
- **Golden set and CI.** Before the first live Monday: 2 to 3 weeks of real signal, hand-grouped, hand-attributed and ranked by the PM. Checks 1 to 10 run in CI against it on every prompt or code change, plus a red-team set of reports that try to change Juno's rules or make it write. The prompt version is tagged in every trace.
- **What only a person can judge.** Whether the merges make sense and the drafts are worth sending. That goes to the Module 5 human rubric (Eval plan).
- **v1 exit criteria** (targets, assumed): 4 Mondays in a row delivered by 09:05; checks 2, 6 and 7 pass on every run; the PM agrees with the top theme on at least 3 of the 4 weeks; and the PM raises the top theme in planning at least twice without opening the raw threads.

## Eval plan

_Stub. Module 5 fills this in: the human eval rubric in `05-evals/human-rubric.md`, with its pass bar._

Until then, the 10 deterministic checks in 06 run in CI against the golden set, and the v1 exit criteria in 06 decide whether v1 ships to more PMs.

## Out of scope

Derived from the verb list in 02 and the blocked tiers in 05.

- **Blocked (write):** creating, editing, assigning, reprioritising, transitioning or closing Jira issues; publishing or editing Notion pages; editing any Slack message other than Juno's own digest in the PM's DM.
- **Blocked (send):** posting to any Slack channel or to anyone but the configured PM; email; anything a customer could see.
- **Not in the verb list:**
  - Reading DMs, private channels, channels shared with other organisations, Notion, support tools or the CRM.
  - Slack search, web search and web fetch.
  - Answering `@Juno` questions in Slack. v1 has no message listener, only a schedule.
  - Full spec drafts in the skill file's format, and risk tables beyond the one Risks row the skill file requires for a possible injection attempt. `model.writeDrafts` writes only the 4 draft types in 06.
  - Storing themes across weeks, and revenue or renewal figures per theme. No verb reads a CRM or writes a theme record.
  - Any tool the model can call by itself.

## Open decisions

These need an answer before the build starts.

1. **Distribution.** An internal app in RocketShip's workspace (assumed here), or a product sold to other companies. Selling it as a non-Marketplace app hits the 1-request-a-minute limit in 01 Context, so it would need a Marketplace listing. Owner: Travis.
2. **Account identity.** Where account identity lives today: the Jira field, email domains or a CRM. This decides how much of the account map is manual. Owner: Travis, with the support lead.
3. **Retention.** Confirm 28 days for reports and 180 days for run records against RocketShip's data retention rules. Owner: Travis.
4. **P1 mapping.** Which Jira priority name counts as P1 for the outage rule. Owner: the Jira admin, at install.
