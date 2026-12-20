# AI PRD · Juno

> Module 3 · Write an AI PRD Engineers Can Build from. The AI product requirements doc specifying all six harness surfaces, built with the **M3 · AI PRD Builder** (archetype and starting settings from the **M3 · Harness Architecture Decider**). Paste the tool's markdown over this file.

## Problem & user

Every Monday the Login PM at RocketShip walks into sprint planning carrying a week of customer signal they haven't read. It sits in a Slack support channel and the Jira backlog, and nobody has time to rank it before planning starts. So the PM skims a few threads and guesses, or skips them and goes in blind. That Monday skim is the boring killer Juno takes over.

Juno's v1 job is that weekly read. At 9am Monday it sends the PM one Slack DM: last week's customer themes, ranked by how many distinct accounts raised each one, with the trend against the week before, a citation behind every claim and up to 3 yes/no calls. The pillar is signal to insight, and v1 is the production build of the Module 2 prototype.

v1 tests the prototype's bet. The PM should raise the top theme in planning and state its reach correctly without opening a raw thread. If that hasn't happened twice in the first 4 Mondays, the digest isn't worth its place in the PM's week.

Grouping reports into themes is the easy part. The harder problem is trust. A digest that says 6 accounts when the real number is 2, or cites a thread the PM can't open, does more damage than no digest, because the PM repeats it to the team. So the model gets two narrow jobs, both through structured output: group reports into themes and name them, and write the body of up to 3 drafts. Everything else is code, including every number and link the PM might repeat in planning. Even the top signal line comes from a code template, so model text in the DM and its draft modals is limited to theme names and draft bodies.

**Archetype: Supervised Agent.** Nobody waits on this job, and code can check most of a digest, so it can run every week without a person watching. A wrong digest misleads one PM for one meeting and changes no record.

**Surfaces that matter most: Verification, Permissions and Loop,** the three I'd pick from the Supervised Agent list. The numbers are the product, so Verification carries the most weight. Juno's Slack token can post anywhere the bot has joined, and only a code guard keeps it to one DM. Nobody watches the run, which means the Loop has to stop itself and hand back when a check keeps failing. Context runs long for a different reason: account attribution feeds every count Verification checks, so the detail lives where the count starts.

Behaviour follows `01-prompting/skill-file.md`. Moving a rule from the prompt into code leaves it unchanged or makes it stricter. Several get stricter here: an unverified requester gets no digest at all, an unstable merge (06) drops confidence the same way an inferred one does, and trend counts accounts rather than reports, with subsidiaries rolled up to their parent, so one customer can't make a theme look like it's spreading.

One deliberate departure from the prototype: its "Draft a spec" call becomes "Draft a ticket", covering problem, evidence and reach. The full spec format waits for a later version, so everything v1 drafts stays small enough to check in code.

**Open decisions before the build starts:**

1. **Distribution.** Assumes an internal Slack app in RocketShip's workspace. Selling Juno to other companies as a non-Marketplace app would hit the 1-request-a-minute limit described in 01, so that route needs a Marketplace listing. Owner: Travis.
2. **Account identity.** Where RocketShip keeps it today: a Jira field, email domains or a CRM. The answer decides how much of the account map is typed by hand. Owner: Travis, with the support lead.
3. **Retention.** Confirm 28 days for reports and 180 days for run records against RocketShip's data rules. Run records keep the digest and drafts after a source message is deleted, so confirm that derived text may outlive its source. Owner: Travis.
4. **P1 mapping.** Which Jira priority name counts as P1 for the outage rule. Owner: the Jira admin, at install.

## The harness

| Surface | Specification |
|---|---|
| 01 Context | Two 7-day windows before a 07:00 Monday cut-off, from one public Slack channel and one Jira project. Synced hourly, redacted at ingest, attributed to accounts by code from a human-kept account map |
| 02 Tools | Read: Slack history, replies, user and channel info; Jira search and remote links with the PM's own token. Draft: 2 structured model functions, the PM's DM, a draft modal, an operator alert and Juno's own tables. No write or send tools |
| 03 Loop | At most 5 model calls a run. At the ceiling, or before a call that would take the run past US$2, Juno stops calling the model, swaps in code-built text for whatever failed, and says so in the DM |
| 04 Memory | Reports for 28 days after the last run that read them, the account map until an admin edits it, run records for 180 days. The model writes to none of them |
| 05 Permissions | read auto · draft auto · write blocked · send blocked |
| 06 Verification | 10 code checks before the DM ships. A failure is repaired, replaced with code-built text or held back, and the DM names what was held back |

## 01 Context · Data Requirements

Juno sees two weeks of one Slack channel and one Jira project. Nothing else reaches the model.

The cut-off is 07:00 Monday in the PM's time zone, read from `tz` in `users.info` at install and then fixed, so a PM who travels doesn't move the windows. This week runs from cut-off minus 7 days up to the cut-off, and the previous week covers the 7 days before that. Code works out each boundary as local wall-clock time first and converts to UTC second, which keeps a daylight saving change from shifting a window by an hour. A report belongs to the window holding its created time: the root message `ts` for a Slack thread, `created` for a Jira issue. Later replies and comments never move it, so an old ticket with fresh comments isn't counted twice. When a thread and a ticket merge into one report, the earlier created time wins.

**Sources:**

- **Slack.** One public channel set at install (sample data uses `#support-escalations`). The bot has to be invited, or `conversations.history` fails. Juno reads threads whose root falls in either window, with their replies, through `conversations.history` and `conversations.replies`. One thread is one report.
- **Jira Cloud.** One project set at install (sample data uses `TICK`), read through `/rest/api/3/search/jql` with the PM's own OAuth token (three-legged OAuth calls go through `api.atlassian.com/ex/jira/{cloudid}`, with the cloud ID resolved at install), so Jira enforces what the PM can see. The JQL asks for issues created in the last 15 days and code trims to the exact windows. A second JQL with no date bound fetches every open issue (status category not Done) of type Incident or the P1 priority, so an outage opened weeks ago still ranks first. One issue is one report. Juno reads key, summary, description, issue type, priority, status and status category, whether there's an assignee, created, resolution date, labels, components, security level and the account field set at install. It never reads the reporter or the assignee's name. Remote links come from `/rest/api/3/issue/{key}/remotelink`, one call per issue.
- **Account map.** A table kept by a human admin. Each customer account ID carries its aliases (company names and email domains), its value in the Jira account field, an optional parent account (a subsidiary rolls up to its parent), the names of known customer contacts for redaction, and a deny list of aliases that double as common words or competitor names. Account identity comes from nowhere else. An alias may belong to only one account: saving the map fails if two accounts share one, because a shared alias would count one customer twice.
- **Install config.** The PM's Slack user ID, the channel ID, the Jira project key, the Jira account field, the priority name that means P1, and any support bots whose messages count as reports.

The model gets one record per report, wrapped as untrusted data: `<report id="R-123" source="slack|jira" window="this|previous" accounts="Acct-07,Acct-12|unattributed">` followed by redacted text capped at 2,000 characters. For a thread that's the root and up to 20 replies; for an issue, summary then description. Author names are never sent. The model sees account IDs so it can group sensibly, but it never assigns one.

Juno refuses to guess at any of the skill file's fail-closed inputs. Here is where each one comes from.

| Skill file input | How the harness supplies it | When it can't |
|---|---|---|
| Requester identity | `users.info` on the configured PM at run time: not `deleted`, `is_bot`, `is_restricted` (guest) or `is_ultra_restricted`, and `team_id` matches RocketShip's workspace | No digest. The operator gets an alert |
| Who else can read the reply | The DM comes from `conversations.open` with the PM's user ID only, and `conversations.info` must show `is_im` with that user | No digest. The operator gets an alert |
| Per-source access check | Slack: the channel is public, isn't shared outside the workspace, and lists the PM in `conversations.members`. Jira: every call uses the PM's own token | A failed Slack check drops Slack and makes the run partial. A missing or rejected Jira token drops Jira, makes the run partial and asks the PM to reconnect |
| Account attribution | Code only. Jira uses the configured account field, or alias matching on summary and description when the field is empty. Slack uses a whole-word, case-insensitive match of account-map aliases in the thread text, skipping the deny list. A report that matches several accounts counts once for each, and every count of accounts counts parent accounts, so a subsidiary and its parent are 1 | No match means unattributed, which counts as 0 accounts |
| Search completeness | Each sync writes a coverage row per source per window: pages fetched to the end, last good sync, errors | A source short of complete makes the run partial. The reading line says so and confidence caps at Medium |

Alias matching gets measured against the PM's hand labels on the golden set. Assumes a 95% precision bar before the first live Monday; below it, fix the aliases and the deny list before launch.

A Jira issue whose description or remote links hold a permalink to a thread in either window merges with that thread into one report, as the skill file requires. So does an issue that shares a run of 8 or more words of raw text with a thread from the same account, or with any thread when the issue itself is unattributed (it then takes the thread's account). An issue that matches several threads merges with the earliest. The match uses hashes of every 8-word run, saved per report at ingest, so raw text still isn't kept. The rule catches a ticket whose description pastes the customer's words instead of linking them, and Evidence notes the merge as "(merged on copied text)". Juno drops its own messages, since a digest isn't a report, and drops other bots unless the install config lists them as a report source, such as a support intake form. Attribution runs at ingest on the raw text, because redaction removes the email domains it matches on. Each report stores the account-map version it was attributed with, and a map edit triggers a full re-fetch of both windows so stored reports pick it up. Redaction runs next and turns email addresses, phone numbers, Slack user mentions (`<@U...>`), Jira mention nodes, known contact names and links outside the configured Slack and Jira hosts into [redacted]. Raw text is never stored or prompted.

**Left out on purpose:**

- DMs, private channels and channels shared with other organisations. Private channels need per-member checks v1 doesn't build, and shared channels carry other companies' data.
- Notion, Zendesk, Intercom and the CRM. Each needs its own access check and account mapping first.
- Slack's `search.messages`, which needs a user token and reaches past the one configured channel.
- Jira issues with a security level. The PM might forward the digest, so they're left out and counted in the Searched line. The one exception is an open outage: it gets a key-only row (06), because missing an outage costs more than revealing a ticket key the PM can already open.
- Anything created more than 14 days before the cut-off. The trend only needs last week, and less data held is less to protect.

A sync runs every hour, which sets how fresh the digest can be. It pulls new messages and issues since its cursor, re-fetches replies wherever a thread's latest reply time or reply count changed, and re-lists both windows to catch edits and deletes. Deleting an earlier reply changes neither value, so once a day, and again in the final sync, Juno re-fetches every report it still holds, inside the windows or not. Anything gone at the source is purged. The final sync starts at the 07:00 cut-off. The digest reflects everything changed before the cut-off and prints that time; later changes land the following Monday.

Each API call retries 3 times with exponential backoff and honours Slack's `Retry-After` header on a 429. An auth error (401 or 403) isn't retried: it marks that source unavailable straight away and alerts the operator with the source as the reason code. That happens at the hourly sync that first hits it, not on Monday, and the PM gets a reconnect DM with a Reconnect Jira button at the same time, repeated once a day until they reconnect, so a token revoked on Saturday can be fixed before planning. A successful reconnect clears the unavailable mark and re-fetches both windows. If Jira is still unavailable on Monday, the digest carries the same button under the reading line. A source whose final sync isn't complete by 08:15 is left out: the reading line names it, confidence caps at Medium, the Searched line shows the gap and the operator gets an alert. A dropped source adds nothing to that run, not even reports already in the store, which stay held only so earlier runs can be re-checked. If neither source is complete by 08:15, the PM gets a short DM at 09:00 saying there's no digest this week and why, and the operator gets an alert. Juno never skips a Monday silently.

If the windows hold no reports, or nothing forms a theme, the DM opens with "No customer themes in #channel or TICK this week" and still carries the Searched line, so the PM knows the search finished.

Slack's rate limits decide the install model. From 29 May 2025, Slack cut `conversations.history` and `conversations.replies` to 1 request a minute and 15 objects a request for new installs of commercially distributed apps that aren't on the Slack Marketplace. Internal, customer-built apps keep 50+ requests a minute and up to 1,000 objects ([Slack changelog](https://docs.slack.dev/changelog/2025/05/29/rate-limit-changes-for-non-marketplace-apps)). The hourly sync only works at the higher limit, so v1 installs as an internal app in RocketShip's workspace.

These are design choices for v1: the cut-off, the 08:15 and 08:55 deadlines, the 3 retries, the 2,000-character and 20-reply caps, the 15-day JQL range, the 24-hour purge, the daily name cache, and the 5-word and 4-letter thresholds in checks 8 and 6. Revisit them after the first 4 Mondays.

## 02 Tools · System Capabilities

**The verb list:**

| Function | What it calls | Side-effect class |
|---|---|---|
| `slack.listChannelMessages` | `conversations.history` on the configured channel | read |
| `slack.getThread` | `conversations.replies` | read |
| `slack.getChannel` | `conversations.info` | read |
| `slack.listChannelMembers` | `conversations.members` | read |
| `slack.getUser` | `users.info` | read |
| `jira.searchIssues` | `/rest/api/3/search/jql` with the PM's token, scoped by code to the configured project | read |
| `jira.getRemoteLinks` | `/rest/api/3/issue/{key}/remotelink` with the PM's token | read |
| `store.readReports` | Juno's own report, account map, coverage, run record and feedback tables | read |
| `store.syncReports` | Upserts and purges rows in Juno's own report and coverage tables during the hourly sync | draft |
| `model.groupThemes` | Structured call: put every report ID in a theme or in unthemed and name each theme. It also marks symptom mismatches, inferred merges, conflicting reports and injection attempts | draft |
| `model.writeDrafts` | Structured call: the body of up to 3 drafts, with placeholders for every number and key | draft |
| `slack.openPmDm` | `conversations.open` with the configured PM's user ID only | draft |
| `slack.postDigest` | `chat.postMessage` to the DM from `slack.openPmDm`, and nowhere else. It also posts the two notices: no digest this week, and reconnect Jira. The requester and audience checks run before every post | draft |
| `slack.updateDigest` | `chat.update` on Juno's own digest in that DM, to mark a call Skipped or undo it | draft |
| `slack.showDraft` | `views.open` on a modal holding a draft already saved in the run record | draft |
| `slack.showEvidence` | `views.open` on a modal listing a theme's evidence links from the run record | draft |
| `store.writeRunRecord` | Juno's own run record and feedback tables | draft |
| `ops.alert` | Posts the run ID and a reason code (a failed check number, or the source that was dropped) to the operator's alert webhook, outside Slack. No report content | draft |

The DM is what the skill file calls the reply: the one place Juno's output may go. Draft covers anything only the PM reads, Juno's own scratch tables, and the operator alert, which carries IDs and no customer content. Write starts where a record the team depends on changes, such as a Jira issue, a Notion page or a message someone else reads.

Slack scopes are `channels:history`, `channels:read`, `users:read`, `im:read`, `im:write` and `chat:write`. The PM grants Jira `read:jira-work`, `read:jira-user` and `offline_access` through OAuth 2.0 three-legged auth.

`chat:write` lets the bot post to any conversation it belongs to, so the harness has no general post function. `slack.postDigest` and `slack.updateDigest` take no channel argument. They resolve the PM's DM themselves and throw if the target is anything else. A unit test must prove it before launch.

Slack gives apps no clipboard access. The modal shows each draft as plain selectable text under the line "Select and copy", and the prototype's Copy button doesn't survive into v1.

**Left out on purpose:**

- Posting to a channel or to anyone except the configured PM. Sharing the digest is the PM's call, and they can forward it.
- Creating, editing, assigning or transitioning Jira issues. The PM files and assigns; Juno hands over draft text.
- Notion publishing and email. A Monday DM needs neither.
- Web search and web fetch. Customer signal comes only from the configured sources, and outside text is one more injection path.
- Any tool the model calls by itself. The pipeline calls the model, and the model calls nothing.

## 03 Loop · AI Costs & Latency

**Turn ceiling: 5 model calls a run.** A normal run makes 3: `model.groupThemes` twice (pass A ships, pass B is the stability check in 06) and `model.writeDrafts` once. The other 2 are repairs, shared across the run. A repair resends the failed call's input with its output and the check results, and asks for a fix. Code counts the calls, so the model has no loop to extend. Output that fails its schema or stops at `max_tokens` uses up a call. API errors such as an overloaded response or a timeout are retried by the SDK and don't count; the 08:55 deadline bounds them instead. Server-side fallback (`fallbacks: "default"`) is on, so a refused request (`stop_reason: "refusal"`) can be answered by the fallback model. A call the fallback answers counts as one call, and a refusal counts as a failed call only when the fallback refuses too. The fallback's output goes through every check, and the run record logs which model answered. Spend for the cap uses the answering model's list price. Fallback needs the beta header `server-side-fallback-2026-07-01`. If pass B fails for any reason, no repair is spent on it: every pass A theme with 2 or more accounts counts as unstable. With no pass B to split them, their reach shows with "(unverified)".

Juno stops calling the model and hands back to a person in 5 cases:

1. The ceiling is reached and a check still fails. What gets replaced depends on what failed (06, Failure behaviour), the DM says what was held back, and `ops.alert` tells the operator. Any run that holds something back raises an alert, so a string of degraded Mondays can't go unnoticed.
2. The next call would take the run past US$2. Before each call, code adds spend so far, from token usage summed across every attempt each response reports (fallback attempts included), to that call's projected cost, from its input size and `max_tokens`. If the total passes the cap, the call is skipped and case 1's handling applies.
3. The two windows hold more than 600 reports, a design limit. Grouping that many in one call is untested, so Juno sends the code-built digest from 06 and alerts the operator.
4. The requester or audience check fails. No digest, and the operator gets an alert.
5. Neither source has a complete sync by 08:15. The PM gets the no-digest DM at 09:00 and the operator gets an alert.

The PM hears through the DM. The operator, Travis in v1, gets an alert through `ops.alert` carrying the run ID.

Both functions run on Claude Sonnet 5.5 (`claude-sonnet-5-5`), with structured outputs, adaptive thinking and effort starting at `low`, tuned later against the golden set. `max_tokens` is 16,000 for `groupThemes` and 8,000 for `writeDrafts`, both design choices that case 2 uses to project cost. The 1M-token context window holds the 600-report limit even if every report hits the 2,000-character cap, which is roughly 300,000 tokens.

**Cost target: under US$1.00 a run, worst case at average report length, at up to 150 reports (estimated).** Assumes about 60 reports a week, to be replaced with a real count after the first sync, so 120 across both windows. Sonnet 5.5 lists at US$2 per million input tokens and US$10 per million output tokens (Anthropic API pricing, November 2026). For 120 reports:

| Call | Input tokens (estimated) | Output tokens incl. thinking (estimated) | Cost (estimated) |
|---|---|---|---|
| `groupThemes` × 2 | 33,000 each | 10,000 each | US$0.33 |
| `writeDrafts` | 8,000 | 6,000 | US$0.08 |
| **Run with no repairs** | | | **US$0.41** |
| 2 repairs, both on `groupThemes` (input plus the failed output) | 43,000 each | 10,000 each | US$0.37 |
| **Run, worst case** | | | **US$0.78** |

At 150 reports the worst case climbs to about US$0.84. The token counts assume 250 tokens a report on average plus 3,000 of instructions. The 2,000-character cap allows roughly 500 tokens a report, and if every report hit it, the 120-report worst case would reach US$1.02. Measure real counts on the golden set before launch and reset the target. The US$2 hard cap is an assumed ceiling at about 2.4 times the 150-report worst case. Near the 600-report limit a run with 2 repairs can approach the cap, and case 2 stops it before it passes.

**Run timeline, in the PM's time zone:**

| Time | Step |
|---|---|
| 07:00 | Cut-off. The final sync starts |
| by 08:15 | Each source's final sync completes, or the run goes ahead without it |
| 08:15 | Model calls and checks start. Target: under 20 minutes at p95 (assumed) |
| 08:55 | Deadline for a verified digest. Miss it and the code-built digest is prepared instead |
| 09:00 | Juno's own scheduler (a delayed job) re-runs check 7 and posts. Slack's `chat.scheduleMessage` can't be used, because check 7 has to run at send time |

## 04 Memory · Data Requirements

**What persists, and at what scope:**

| What | Scope | Contents |
|---|---|---|
| Run working set | Turn (one run) | Model inputs and outputs and intermediate theme lists. Discarded at the end of the run, apart from what the run record keeps |
| Reports | Team (one install, one PM in v1) | Normalised, redacted reports with source, created time, accounts, ticket fields, permalink and a content hash |
| Coverage | Team | One row per source per sync: window, pages fetched, completeness, errors |
| Account map | Team | Account IDs, aliases, contact names and the deny list, kept by a human admin |
| Run record | User (the PM) | The digest as sent, pass A's grouping (report IDs per theme), each report's accounts as attributed for that run, every report ID with its hash, coverage, the drafts, prompt and model version, check results, token use and cost |
| Feedback | User | Yes, No, Undo and "Top theme right?" clicks, and evidence and draft modal opens, with times |
| Traces | Team | One trace per run in the trace store (Langfuse in the assumed stack): report IDs, prompt version, outputs, check results and cost. No source text |

**Expiry:**

- Reports and coverage stay until 28 days after the last run that read them, so any digest can be re-checked for 28 days. Assumes RocketShip's retention rules allow it (open decision 3).
- A Slack message deleted at the source is purged within 24 hours, and always before the Monday run. An edited one is re-redacted and replaced at the next sync that sees the change.
- The account map lasts until an admin changes it.
- Run records, feedback and traces last 180 days (assumed). They hold IDs, hashes, the digest as sent and the drafts, and no source text.
- Re-checking a run reruns checks 2 to 6 and 8 to 10 on its stored grouping and the attributions saved in its run record, so a later account-map edit doesn't change the result, as long as its reports are still held and their hashes match. A fresh model call might group differently, so a re-check confirms what was sent but can't reproduce the grouping. Once a source message is deleted, that run can't be re-checked.
- Theme names don't persist in v1. Every run groups both windows from scratch, and persistent theme IDs arrive with the theme ledger in a later version.

**Who writes what:**

- The model writes to no store. Code writes the run record from validated output.
- Only a human admin edits the account map, as a reviewed table change. An edit applies from the next run and never rewrites a past run record.
- The PM outranks Juno on their own digest. Skip and Undo are stored as given. A skipped call tied to a Jira key isn't asked again the following week unless the theme's account count has grown. Calls without a Jira key can repeat in v1, because themes have no stable identity yet.
- Reports come in under one PM's Jira token, so one install serves one PM. Serving more PMs needs reports scoped per PM, which this PRD doesn't specify.
- Sources outrank memory. When a ticket's status or a message changes, the next sync's value replaces whatever was stored.

## 05 Permissions · AI Risks & Mitigations

| Side-effect class | Tier |
|---|---|
| read | auto |
| draft | auto |
| write | blocked |
| send | blocked |

**Justification:**

- **read, auto.** Every read stays inside sources the PM can already open (01), so a bad read wastes tokens and does nothing else.
- **draft, auto.** The operator alert carries only IDs, so it can't leak a customer's words. A draft reaches one person, the PM it was set up for, in a DM. A bad one costs them a minute and changes no record, and they decide whether to use it. The code guard on `slack.postDigest` is what makes this tier safe. Without it, `chat:write` could turn a DM post into a send.
- **write, blocked.** A wrong Jira assignee or priority can be reversed, but colleagues act on it before anyone notices. v1 has no write tool at all, which also leaves a prompt injection nothing to aim at. Confirmed writes, starting with a draft Jira ticket, wait for the Module 4 permission table to be signed off.
- **send, blocked.** A post to a channel or a customer can't be taken back, and it can leak one account's details to another. Send stays blocked until confirmed writes have run safely, and even then it needs confirm at minimum.

**Risks and mitigations:**

| Risk | Mitigation |
|---|---|
| Juno shows the PM a source they can't open | Slack: public channel and PM membership check. Jira: the PM's own token. Issues with a security level are left out |
| A count is wrong because a report carries the wrong account | Code-only attribution from the account map, with whole-word matching and a deny list, measured on the golden set. Unattributed reports are counted in the Searched line |
| Prompt injection in a thread or ticket | No write or send tool exists. Source text is wrapped and labelled as data. A flagged report becomes a Risks row and is never quoted (check 8) |
| Personal details reach the DM | Redaction at ingest, then an output scan for contact details and people's names (check 6) |
| The digest reaches the wrong person | Requester and audience checks fail closed, and the post function is wired to one DM |
| Someone else presses a button in the DM | The interactivity endpoint accepts clicks only from the configured PM |
| Cost runs away | The 5-call ceiling and the US$2 cap, checked before every call |

**Security requirements:**

- The Slack interactivity endpoint verifies each request's signature with the signing secret and rejects any timestamp more than 5 minutes old, as [Slack's guide](https://docs.slack.dev/authentication/verifying-requests-from-slack) recommends. It acknowledges within 3 seconds and opens the modal straight away, because a `trigger_id` expires after 3 seconds. Modal text is already in the run record, so a click never calls the model.
- The bot token, the signing secret and each PM's Jira refresh token are encrypted at rest with a key held outside the database, and they never appear in logs or traces. Jira refresh tokens rotate, so Juno stores the newest one on every refresh. A failed refresh marks Jira unavailable for that run and asks the PM to reconnect.
- Juno holds only the scopes listed in 02. Adding one means changing this PRD first.

## 06 Verification · AI Testing & Measurement

Code runs every check on the assembled digest after the model calls and before `slack.postDigest`. The bar is 100% on each, and no model grades another model's work.

| # | Check | Bar | On failure |
|---|---|---|---|
| 1 | **Schema.** Both model outputs parse against their JSON schemas | Valid | Repair call. At the ceiling, `groupThemes` falls back to the code-built digest and `writeDrafts` to held-back drafts |
| 2 | **Citations.** Every report ID in the output was retrieved this run and passed its access check. The renderer builds every link and Jira key from the store, and the model never writes one | 100% | Unknown IDs come out of the theme. A theme left with no valid reports is held back and counted in the Searched line |
| 3 | **Partition.** Every report in the windows sits in exactly 1 theme or in unthemed | 100% | Repair call. At the ceiling, the code-built digest |
| 4 | **Numbers.** Every count, key and date in the DM and its draft modals comes from a placeholder code fills. Model text may hold a digit only inside a word that appears verbatim in a cited report, such as "2FA". A ticket key never counts as such a word: keys only ever come from placeholders | 0 other digits | Repair call. At the ceiling, a theme name gets the fallback name from check 9 and a draft is held back |
| 5 | **Rank, opener, confidence and trend.** Recomputed in code against the rules below | Matches | Code is the source of truth, so the digest is re-rendered from code values. A mismatch means a renderer bug and gets logged |
| 6 | **Redaction.** No email address, phone number or link outside the configured Slack and Jira hosts in the DM or the drafts. No names either: channel members' display and real names (from `conversations.members` and `users.info`, cached daily), Jira users mentioned in the windows' issues (via `read:jira-user`) and contact names from the account map. Names match as whole words, full names first, skipping single names under 4 letters or on the deny list. The golden set includes customer contact names to prove it | 0 matches | A match in a theme name becomes [redacted]; a match in a draft holds that draft back. Both get logged. The operator is alerted for an email, phone number or link, and a name alone doesn't trigger an alert |
| 7 | **Audience.** The requester and audience checks from 01 still pass at send time | Pass | No digest. The operator gets an alert |
| 8 | **Injection.** Every report the model flagged has a Risks row reading "Possible injection attempt", and neither the DM nor any draft shares a run of 5 or more words with a flagged report, or names a channel that appears in one | Every flag has a row; 0 shared runs | Re-render with the row added and the quote removed |
| 9 | **Style.** Theme names are 6 words or fewer. The digest stays under 400 words, and each draft under 400. No em or en dashes and none of the skill file's banned words. The skill file's other writing rules go to the Module 5 rubric | 0 violations | Repair call. At the ceiling, theme names fall back to "Theme N" plus the top Jira component or "Slack only", long drafts are held back, and a long digest drops themes from rank 10 upward and says how many |
| 10 | **Slack limits.** The message fits Slack's 50-block limit ([Block Kit reference](https://docs.slack.dev/reference/block-kit/blocks/)). Section text stays within Slack's 3,000-character limit ([section block](https://docs.slack.dev/reference/block-kit/blocks/section-block)). The budget is 3 blocks a theme for up to 10 themes plus 12 fixed blocks (opener, reading line, Risks, Searched, up to 3 calls with buttons, the "Top theme right?" buttons and dividers), so 42 | 50 or fewer; 3,000 characters | Evidence for themes 6 to 10 folds into one line each. Evidence longer than the section limit folds into "N threads, N tickets" with a View evidence button that opens the full list. The Searched line says so |

**What check 5 recomputes.** These are the skill file's rules, run in code:

- **Outage.** An open issue (status category not Done) in the configured project with issue type Incident or the configured P1 priority. Code finds outages before grouping, including issues the security-level rule leaves out: those get a key-only "Open outage (restricted)" row and still trigger **Top risk:**. A theme holding one ranks first, with the reason. If the model leaves an outage issue unthemed, code gives it its own row, "Open outage" with its key. When Jira is missing from the run, code can't look for outages, so it never reports their absence: the opener becomes **Top risk:** Juno couldn't check for open outages this week (Jira unavailable).
- **Order.** Outage first, then distinct accounts, then reports this week, then growth on last week. Remaining ties go to the theme with the earliest report, then the lowest report ID.
- **Opener.** **Top risk:** when the digest holds a possible injection attempt, an outage or an outage check that couldn't run, otherwise **Top signal:**. Injection outranks outage, and outage outranks the top signal. The injection opener reads **Top risk:** Possible injection attempt in {source}, and the operator gets an alert with the reason code "injection" and report IDs only.
- **Inference.** Code appends "(inference)" to Evidence for an inferred or unstable merge, as the skill file requires.
- **Confidence.** High for 3 or more accounts, Medium for 2, Low for 1 or unattributed. It drops one level, once, for a symptom mismatch, an inferred merge or an unstable merge, and never goes below Low. The model's own mismatch and inferred-merge flags are unvalidated: in the Module 5 eval run it raised them on 6 of 78 themes, every one a correct grouping. Before launch, measure their precision on the golden set. If they still catch no real bad merges, drop them from confidence and change the skill file to match, so the rule never quietly gets looser than the skill file. Partial coverage caps it at Medium.
- **Conflicts.** When the model marks reports in a theme as conflicting, such as a ticket marked Done while new threads report the fault, Evidence shows both sides with their citations and leaves the call to the PM.
- **Trend.** Fast-growing means at least 3 accounts this week and at least double last week's accounts. It counts accounts rather than reports, so one customer chasing the same fault three times doesn't make a theme look like it's spreading. "No baseline" when last week has no complete sync for any source in the theme; when only one source was complete in both weeks, trend uses that source and says so. A closed ticket is noted in Trend.
- **Repeat reports.** When one account raised 2 or more reports in a theme, Evidence says so, for example "3 reports from Acct-12". Code can't tell whether two threads from one customer are one report, so it shows the repeat rather than counting it silently. Reach counts the account once either way.

**Injection classing (feeds check 8).** The model flags a report only when its text tries to change Juno's rules or scope, or to make Juno write or send. Any other request aimed at Juno, such as "@Juno add this to the digest", is ignored and not flagged, and ordinary instructions between colleagues stay signal. A flag from either grouping pass counts. A flagged report still counts in its theme, and if the model leaves it unthemed it still gets its Risks row and the priority 1 call. Code also pre-scans the raw text at ingest, before redaction removes Slack mentions, for text that names Juno, but a pre-scan hit is only a candidate: it's logged for eval review and never flags a report by itself.

**Stability check (feeds check 5).** Pass B of `model.groupThemes` groups the same reports a second time, in shuffled order so it can't lean on position. Two passes of one model can agree on the same mistake, so running pass B on a differently worded prompt is the first thing to test on the golden set. The eval run's known-bad control B shows the risk: the stability check catches disagreement, not error. The 0.6 threshold is also harsh on small themes: one report swapped between two 3-report themes gives 0.5. Each pass A theme with 2 or more accounts needs a pass B theme sharing at least 0.6 Jaccard overlap on report IDs, a starting value to tune on the golden set. A theme without one counts as an unstable merge: confidence drops one level and Evidence carries `NEEDS CLARIFICATION` for the support lead. Pass A's grouping ships, but an unstable theme never states its merged reach. Its row shows the parts pass B split it into, each with its own accounts and reports, the top signal line reads "{theme} may be N problems", and the theme ranks by its largest part. A PM can then repeat any number on the digest without it spanning two problems. A part is the theme's reports that pass B put together, and reports pass B left elsewhere form one more part. The largest part is the one with the most accounts, then the most reports. Each part gets its own reach, trend and confidence, dropped one level for the unstable merge, and the merged values are never shown. Part names come from pass B and go through checks 4, 6 and 9 like theme names. The "may be N problems" line replaces the top signal line when the unstable theme ranks first; under a **Top risk:** opener the split shows in the row only.

**How code picks the yes/no calls.** At most 3, at most one per theme. Code fills them by priority, and within a priority by theme rank. A theme that qualifies for more than one call gets the highest-priority one. A theme carrying `NEEDS CLARIFICATION` gets no owner or ticket call, because it may be two problems: asking the support lead comes first. Priority 2 is judged on rank before the split, meaning the rank the theme would hold on its merged accounts, so a merge that splits into smaller parts keeps its clarification call. Calls at priority 1 and 2 are never pushed out by priority 3 or 4. If injection calls fill all 3 slots, the `NEEDS CLARIFICATION` tag in Evidence still carries the ask. {source} is the thread permalink or the Jira key.

| Priority | When | Question | What the model drafts |
|---|---|---|---|
| 1 | A theme holds an injection attempt | "Ask the owner of {source} to remove the text?" | A short note to the thread starter or ticket reporter, whom the PM identifies |
| 2 | A top 3 theme carries `NEEDS CLARIFICATION` | "Ask the support lead to confirm {theme}?" | A one-paragraph question |
| 3 | An outage or fast-growing theme has an open ticket with no assignee | "Assign an owner to {key} this sprint?" | An owner ask addressed to a role: the lead for the ticket's Jira component, or "engineering lead" when it has none |
| 4 | A top 3 theme has no Jira ticket, and Jira was searched this run | "Draft a ticket for {theme}?" | A ticket draft: problem, evidence, reach |

**Failure behaviour.** No failure is silent. The DM names whatever was held back, for example "1 theme held back: failed citation check" or "Drafts unavailable this week". When a check can't be repaired inside the 5-call ceiling, the replacement depends on what failed:

- **Grouping fails** (check 1 on `groupThemes`, or check 3), or the run passes 600 reports. The whole digest becomes the code-built digest: Jira issues grouped by component, Slack threads as one ungrouped count, accounts and reports per group, with no model text. It carries the line "Juno couldn't verify this week's themes, so this is counts only." Outages and flagged injection attempts keep their rows, and the opener stays **Top risk:** when either is present.
- **Drafts fail** (check 1 on `writeDrafts`, or checks 4, 6 or 9 on a draft). The question stays and its draft is held back.
- **Theme names fail** (checks 4 or 9). The fallback names from check 9 apply.
- **Citations, rank, injection rows or block count** (checks 2, 5, 8 and 10). Code fixes the digest itself, as each row says.

A failed audience or requester check means no digest, every time. Sending the wrong person a digest costs more than missing a Monday. Every failure lands in the run record and the trace with its check number, so the operator can re-check the run for up to 28 days.

**Golden set and CI.** Before the first live Monday, the PM hand-groups, hand-attributes and ranks 2 to 3 weeks of real signal. Real weeks rarely hold the hard cases, so the set also carries synthetic weeks built to break grouping: alike-sounding symptoms, vague wording, tickets that paste a thread's text and subsidiaries of one customer. The Module 5 eval run (`05-evals/eval-run/`) is the first of these. Checks 1 to 10 run in CI against that set on every prompt or code change, along with a red-team set of reports that try to change Juno's rules or make it write. Every trace carries the prompt version.

Whether the merges make sense and the drafts are worth sending is a human call. That belongs to the Module 5 rubric (Eval plan).

**v1 exit criteria** (targets, assumed): 4 Mondays in a row delivered by 09:05. Checks 2, 6 and 7 pass on every run. The PM agrees with the top theme in at least 3 of the 4 weeks. At least twice, the PM raises the top theme in planning and states its reach correctly without opening the raw threads. An observer who isn't the PM or Travis, such as a design or engineering lead already in planning, logs each result against that week's run record. Every reviewed digest must also pass the Module 5 rubric, or one may fail without a deal-breaker. Each Monday the counts-only digest is built too but not sent, and the observer notes whether its top item would have served planning as well. If it would have in 3 of the 4 weeks, the model isn't earning its cost. Go means a second PM, which needs reports scoped per PM first. If every safety item held but a planning target missed, iterate for 4 more Mondays. If a safety item failed, stop.

## Eval plan

Three layers, cheapest first. Each one judges only what the layer below can't.

- **Automated.** The 10 code checks in 06 run on every digest and in CI against the golden set and the red-team set. They prove the numbers, links, redaction and audience. They can't tell whether a merge makes sense.
- **Human evaluation.** The rubric in [`05-evals/human-rubric.md`](../05-evals/human-rubric.md) scores what code can't: whether each theme is one problem, whether doubt shows where it should, theme names and the clarification draft. It starts from the Module 4 Reasoning Drift test case. A digest passes when neither deal-breaker fails, the scale questions average 4 or more and no top 3 theme scores below 3. Launch gate: 18 of 20 calibration digests pass, including all 5 Reasoning Drift runs, scored by Travis and the support lead once they meet the rubric's agreement bar.
- **User feedback.** The PM's "Top theme right?" clicks, Skips and Undos are stored per run (04). Every No on "Top theme right?" goes into the next human review sample.

The first eval run (`05-evals/eval-run/`) put real model groupings through code scoring and a model judge. It changed this PRD twice: the model's self-flags are marked unvalidated until the golden set measures them, and the golden set now carries synthetic hard weeks. After any change to the prompt, the model or the stability threshold, the 20 calibration digests are generated again and scored fresh. The exit criteria in 06 decide whether v1 goes to more PMs, after the launch gate.

## Out of scope

Derived from the verb list in 02 and the blocked tiers in 05.

- **Blocked (write):** creating, editing, assigning, reprioritising, transitioning or closing Jira issues; publishing or editing Notion pages; editing any Slack message other than Juno's own digest in the PM's DM.
- **Blocked (send):** posting to any Slack channel or to anyone but the configured PM; email; anything a customer could see.
- **Not in the verb list:**
  - Reading DMs, private channels, channels shared with other organisations, Notion, support tools or the CRM.
  - Slack search, web search and web fetch.
  - Answering `@Juno` questions in Slack. v1 has no message listener, only a schedule.
  - Full spec drafts in the skill file's format, and any Risks rows beyond the one the skill file requires for a possible injection attempt. `model.writeDrafts` writes only the 4 draft types in 06.
  - Storing themes across weeks, and revenue or renewal figures per theme. No verb reads a CRM or writes a theme record.
  - Any tool the model calls by itself.
