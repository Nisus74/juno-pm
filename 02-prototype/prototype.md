# Prototype · Juno

> Module 2 · Prototype the Idea Worth Building. The working build that tests your idea, made with your build tool of choice.

## Prototype link

[Juno Monday signal digest](https://claude.ai/artifact/671do3xrJgj8kwQ9omVtmJ), a clickable single-screen prototype built in Claude. Press **Test session** in its header to run the assumption test, or to switch between the normal, partial search, no signal and injection scenarios.

![Monday digest with a source open](screenshots/01-digest-with-source.png)

![Owner ask drafted inside the DM](screenshots/02-draft-owner-ask.png)

The same canvas holds a second screen, a [10x concept](screenshots/03-10x-concept.png) that adds ARR renewing per theme, a mid-week alert and a ledger of whether recent fixes worked.

<details>
<summary>Build prompt (Role, Task, Constraints, Format)</summary>

**Role:** You are a front-end prototyper building one low-fidelity screen for a product test. You build fast, readable mock-ups.

**Task:** Build the Slack DM that Juno PM, RocketShip's AI Associate PM, sends the Login PM at 9am Monday before sprint planning. It shows:

1. A bold "Top signal" line naming the top theme, its reach, its trend and its sources.
2. An italic reading line: "Reading: signal to insight, last 7 days."
3. Four themes as Slack-style bullets, ranked by distinct accounts, then reports. Each shows its name, a confidence pill, "N accounts, N reports", the trend and evidence links. Use: Login retry storm (6 accounts, 9 reports, up from 2, fast-growing, High); CSV export times out (3, 5, up from 3, High); Dashboard filter resets on refresh (2, 2, same as the previous window, Medium); SSO timeout on mobile (1, 3, new, Low, marked NEEDS CLARIFICATION as a possible shared root cause with theme 1).
4. "Needs your call" with 2 yes/no questions: assign an owner to TICK-4421, and draft a spec for the CSV export timeout. Yes opens the draft inside the DM with a Copy button. No marks it skipped. Both can be undone.
5. A Searched line that adds up: what was searched, what was found and what formed no theme.

Clicking an evidence link opens a side panel with the placeholder source, its account IDs and one redacted contact. A Test session button opens a facilitator panel with the task script, a timer, a log of source opens, a switch that hides "Needs your call", three tick boxes for what the PM did, and scenario buttons for partial search, no signal and a flagged injection attempt.

**Constraints:**

- One screen. No login, navigation, settings or backend. Hard-code all data and label it as sample data.
- Juno never acts. No button posts, assigns, edits a ticket or publishes a page, and every label says what the button does.
- Account IDs like Acct-07 only. No company names, revenue, contract values or contact details.
- Every theme and every draft line shows its source. Drafts are labelled Draft.
- If Copy fails, say so and leave the text selectable.
- Australian English. No em or en dashes in visible text.

**Format:** A Slack-like desktop layout with a dark sidebar of channels and DMs, and the Juno DM in a white main pane. Confidence pills are blue for High, amber for Medium and grey for Low, with a one-line key below. Use real buttons and headings, visible focus and 40px targets. Fits a 1440px laptop screen until a draft or panel opens.

</details>

## What it demonstrates

Juno's 9am Monday Slack DM gives the Login PM a ranked, cited list of the week's customer themes, and tests one guess: that they will raise the top theme in sprint planning, and state its reach correctly, without opening the raw threads.

## Debrief

- **What worked:** The screen keeps the Module 1 skill file's behaviour. Juno reads and drafts only, so every button opens a source, copies a draft or skips a question, and nothing posts. Ranking by distinct accounts prioritised the login retry storm with no judgement call needed.
- **What broke / felt like a toy:** The first build broke Juno's own ranking rule by putting a 1-account theme above a 2-account one. It also couldn't test the assumption. Sources were plain text, so there was nothing to open, and the first question pointed straight at the answer.
- **What I'd change next pass:** Run the test session with a few PMs, with "Needs your call" hidden, on the normal and partial search scenarios. Then feed it a week of real Slack and Jira signal, with code doing the counting and ranking and the model only grouping and naming themes.
