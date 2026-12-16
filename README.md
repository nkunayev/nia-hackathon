# NIA · Persistent personal opportunity intelligence

You just moved to San Francisco. Which of the 100 people you met could help you
land your first pilot? NIA ranks opportunities against your profile and goal,
shows the original conversations and prepares a private next step. Follow-ups
and promises stay separate. Nothing is sent.

[90-second demo](DEMO.md) · [Submission](SUBMISSION.md) · [Engineering decision](DECISION.md)

## Verify the submission

Use the [submission branch](https://github.com/nkunayev/nia-hackathon/tree/codex/nia-hackathon)
for Track 2, Persistent Personal Agent. After setup, run `python -m pytest -q`
for the offline checks. These use test doubles and need no API key.

For live verification, follow the [conference setup](#conference-demo).
Add [Leona’s note](examples/manufacturer.txt) and inspect the QuoteKit match.
Stop the server, keep the same terminal and `NIA_SPACE`, then run
`python -m nia ask "Which opportunities best advance my goal in the next 30 minutes?"`.
Check the original source quotes and `writes: 0` without reloading the samples.
Rankings can vary. The [small demo](#small-demo-and-cli) uses just two initial sources.

Open the [Entire decision](https://entire.com/gh/nkunayev/nia-hackathon/commit/0774060171db350babfd9d8ab0c305a501e9d23c)
or run `entire checkpoint explain 01M9XWARV583YJ8DFZSV5JT3RE` in the Entire clone.
The [decision notes](DECISION.md) explain why NIA verifies the recipient.

## Run locally

Use the existing environment if you have it. For a **fresh checkout only**,
use Python 3.12 and create a private environment file if one does not exist.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
test -e .env || cp .env.example .env
```

Set `ANTHROPIC_API_KEY` privately in `.env`. Optionally add `GEMINI_API_KEY`
(the old Gemini `LLM_API_KEY` also works). Keep the FastEmbed settings.
Never paste keys into notes or terminal output.

- `NIA_PROVIDER=auto` prefers Claude Haiku 5.5 for Cognee and recommendations.
  Without a Claude key it starts with Gemini 3.1 Flash-Lite. With both keys,
  network failures, timeouts, 429s and server errors during recommendation
  generation can send the request to Gemini. An invalid Claude key or
  malformed response raises an error.
- Force `NIA_PROVIDER=anthropic` to use Claude only. For an indexing outage,
  stop the process and restart with `NIA_PROVIDER=gemini`. Cognee writes use
  a single provider per process. Resume an interrupted import in the same space.
  `python -m nia doctor` reports the configured model without printing credentials.

## Conference demo

Use a fresh space. The [fictional event](data/nia/network.psv) contains 100
people across nine industries. The first import seeds an editable fictional
profile. Index before presenting. The import uses paid API calls.

```sh
source .venv/bin/activate
export NIA_SPACE=sf_$(date +%s)
python -m nia doctor
python -m nia network
NIA_PORT=8747 python -m nia serve
```

Open [NIA](http://127.0.0.1:8747). In a profiled conference, opening the page
or returning to the overview runs a fresh 30-minute plan. **Edit profile**
changes your background and goal, expires old actions and reranks the feed.
Older conference spaces can opt in using the same button after a server restart.
Read **Why this?**, edit a private draft, then save a task. Ask “Who should meet
each other?” for the separate introduction view. The [walkthrough](DEMO.md)
includes a new customer note and a permission change.

## Optional Entire decision

With the server stopped and the same NIA_SPACE selected, `python -m nia decision`
sends only the [reviewed decision document](data/nia/decision.md) from the
project to the configured Cognee pipeline for indexing. This uses paid provider
calls. The separate dataset is `nia_<space>_life_build`. Restart the server
and expand **How was NIA built?** to recall the excerpt and open its checkpoint.
If verification fails, the panel labels the local project summary separately.

## Small demo and CLI

For a quicker setup, use this separate two-source space.

```sh
source .venv/bin/activate
export NIA_SPACE=rehearsal1
python -m pip check
python -m nia doctor
python -m nia load
python -m nia ask "What did I build, and what did I promise the other builder?"
python -m nia serve
```

Open [127.0.0.1:8000](http://127.0.0.1:8000). Choose **Add conversation** and
paste [the new conversation](examples/buyer.txt). Select a map node or
**Why this?** to inspect the supporting passages. Review the editable draft.
**Create task** saves locally. **Mark done** records your manual completion.
**Back to overview** clears the transient view while retaining memory and tasks.

Stop the server with Control-C before opening the same embedded store from
another process. Here is the CLI equivalent, including a separate read after
the new observation and another after a correction. A duplicate add triggers
a new search without creating another receipt.

```sh
python -m nia add examples/buyer.txt
python -m nia ask "What should I follow up on?"
python -m nia correct examples/correction.txt
python -m nia ask "What should I follow up on?"
```

## How the evidence works

- **Thread** keeps the portfolio and earlier conversation as separate permanent
  Cognee memories. The load command reads just those two files. A digest of
  workspace, kind and normalized text labels each note. A write becomes ready
  only when Cognee can return its labeled passage.
  The opt-in `network` import writes a separate labeled passage per source
  in batches of ten. Every passage must be retrieved before it is marked ready.
- **Orbit** runs graph context and chunk recall for each query. The personal feed
  compares the goal with eligible retrieved notes. Source IDs found in graph
  context receive priority after the new note and portfolio, and break ties
  in the ranking prompt. Graph text cannot supply a quote. The model selects numbered
  sentences. NIA checks the contact, source and project, then copies exact text.
  A customer match needs a portfolio source and a different buyer source.
  Advice, community and career matches can use a contact plus the user's goal.
  The trace identifies the sources. Explicit introductions use the older
  two-party matching path. Empty recall yields no recommendations.
- **Promise** keeps dated obligations separate from personal opportunities.
  The feed ranks by personal benefit and the map centers on you. A
  short-lived handle authorizes a task. The unique database ID is independent
  of the model wording and conversation. A new discovery expires past handles.
  A time budget uses an estimate of ten minutes to check and prepare each
  follow-up. Only explicit promises provide dates. Pausing either person in
  a proposed introduction also pauses its open task.
- **Update relationship** takes the person's name and an explicit pause or restore
  choice. A pause blocks actions immediately, including during a failed write.
  The dated correction is saved separately in Cognee. Restoring requires
  another explicit correction and successful indexing. Earlier notes remain.
  This feedback loop changes permissions without retraining the model.

## Local state and limits

`NIA_SPACE` defaults to `demo`. Use 1–32 lowercase ASCII letters, digits or
underscores. Each space gets a dataset `nia_<space>_life` and its own
`.nia/spaces/<space>/` system and data directories and SQLite database.
Receipts include text for integrity checks, timestamps and correction state.
The database also stores tasks. Keep the directory intact. To rehearse again,
pick a new space. The repository contains no preloaded database.

FastEmbed runs locally and may download weights initially. Cognee sends note
content to the configured provider. NIA sends the profile, question and
eligible retrieved passages to Claude or Gemini for structured interpretation.
Internet, quota and provider availability matter. There are no cached answers.
The app binds to loopback and checks browser origins. It has no accounts,
cross-device sync or encryption at rest. Use a single server and fictional
data only. Keep the server, CLI and terminal on the same machine.

Notes are limited to 4,000 characters. Each search requests up to 20 graph
results or 150 chunks. The conference roster must fit within chunk recall.
Short, explicit English notes work best. Similar names can be
ambiguous. Use full names for corrections. The CLI correction expects a
leading subject as in the example. Dates need a full month, day, year, time
and Pacific zone for automatic scheduling. Read the quoted promise for other
formats. Matches are proposals and model output can vary. Review before copying.

If startup fails, run doctor and check the environment privately. Doctor checks
local configuration and SDK availability. A live query verifies access. For
indexing delays, wait and retry the identical note. For a failed request,
use Retry or ask again after checking the connection and quota. The Gemini recommendation path makes
one automatic retry for temporary errors, honoring a provider delay
of up to 60 seconds. If a task
handle expired, run Discover opportunities again. Stop any other server using
port 8000 before launching. Never delete a working space to resolve an error.

## Verification

Tested with Python 3.12.16, Cognee 1.6.13, FastEmbed 0.9.1, Claude Haiku 5.5 and Gemini 3.1
Flash-Lite. [Direct dependency versions](requirements.txt) match the local
environment. The standard suite uses injected test doubles. Live tests create
unique persistent test spaces, make billable calls and can take several minutes.

```sh
python -m pytest -q
python -m pytest -q -m live
```
