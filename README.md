# NIA · Persistent personal opportunity intelligence

You met 100 people in three days, made 12 promises and have 30 minutes
between meetings. Who should you contact first? NIA searches your notes,
connects a need to a specific offer and shows what you promised. Check both
sources, review a private draft and save a follow-up. Nothing is sent.

[90-second demo](DEMO.md) · [Submission](SUBMISSION.md) · [Engineering decision](DECISION.md)

## Run locally

Use the existing environment if you have it. For a **fresh checkout only**,
use Python 3.12 and create a private environment file if one does not exist.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
test -e .env || cp .env.example .env
```

Privately set `LLM_API_KEY` in `.env` to your Google AI Studio key. Keep
`LLM_PROVIDER`, `LLM_MODEL`, `EMBEDDING_PROVIDER`, `EMBEDDING_MODEL` and
`EMBEDDING_DIMENSIONS` as provided. NIA checks these before importing Cognee.
Never paste keys into notes or terminal output. Existing shell variables take precedence.

## Conference demo

Use an unused space for the first import. The [fictional event](data/nia/network.psv)
includes seven roles across nine industries, six dated commitments and one
explicit opt-out. It takes several minutes and uses Gemini quota. Import before
presenting. Reuse the same space to resume an interrupted import.

```sh
source .venv/bin/activate
export NIA_SPACE=summit100
python -m nia doctor
python -m nia network
NIA_PORT=8001 python -m nia serve
```

Once loaded, run only the serve command with the same space. Open
[the conference](http://127.0.0.1:8001) and choose **Plan my next 30 minutes**.
Select a numbered match for its evidence. Each point is a retrieved contact.
The colored groups show industries. The blue lines show proposed connections.
Use **List view** or search by skill, company or city. Select a person and
choose **Find a match** to focus the search.

Save [a new manufacturing conversation](examples/manufacturer.txt) through
**Add memory**. Inspect the matches and save a task. Select **New conversation**
and submit the default question to recover the lead. Use **Correct memory** with
[the founder's opt-out](examples/pause-founder.txt) to see affected tasks pause.
The directory counts imported profiles. New free-text notes are separate
memories and can trigger recommendations without changing the roster.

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

Open [127.0.0.1:8000](http://127.0.0.1:8000). Choose **Add memory** and
paste [the new conversation](examples/buyer.txt). Select a map node or
**Why this?** to inspect the supporting passages. Review the editable draft.
**Create task** saves locally. **Mark done** records your manual completion.
**New conversation** clears the transient view while retaining memory and tasks.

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
- **Orbit** runs scoped graph context and chunk recall on every query. Graph
  presence ranks the chunks. Gemini selects buyer and builder roles and
  cites numbered sentences. The server takes each quote directly from the
  selected passage and checks each source, recipient and project.
  Two different sources are necessary for a match.
  With empty recall there is no opportunity. SQLite never searches for one.
  The map depicts proposed connections derived from passages. Select a node
  to inspect evidence. The trace lists actual retrieval types and IDs.
  For a large event, NIA searches around the latest note, the selected
  contacts or the earliest dated promises. It reports the number of contacts
  retrieved separately from the smaller set compared by Gemini. This is a
  shortlist, so useful connections can be missed.
- **Promise** extracts commitments and explicit Pacific deadlines, puts
  dated obligations first and generates a recipient-specific preview. A
  short-lived handle authorizes a task. The unique database ID is independent
  of the model wording and conversation. A new discovery expires past handles.
  A time budget uses an estimate of ten minutes to check and prepare each
  follow-up. Only explicit promises provide dates. Pausing either person in
  a proposed introduction also pauses its open task.
- **Correct memory** takes the person's name and an explicit pause or restore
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
content to Gemini to build memory. NIA sends the current question and selected
passages to Gemini for structured interpretation. Internet, quota and provider
availability matter. There is no alternate provider or cached answer.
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
use Retry or ask again after checking the connection and quota. NIA makes
one automatic retry for temporary model errors, honoring a provider delay
of up to 60 seconds. If a task
handle expired, run Find connections again. Stop any other server using
port 8000 before launching. Never delete a working space to resolve an error.

## Verification

Tested with Python 3.12.16, Cognee 1.6.13, FastEmbed 0.9.1 and Gemini 3.1
Flash-Lite. [Direct dependency versions](requirements.txt) match the local
environment. The standard suite uses injected test doubles. Live tests create
unique persistent test spaces, make billable calls and can take several minutes.

```sh
python -m pytest -q
python -m pytest -q -m live
```
