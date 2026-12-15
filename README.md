# NIA · Persistent personal opportunity intelligence

After a networking event, enter a new observation. NIA finds a follow-up,
shows which earlier promise it serves, and lets you save a task. The local
prototype is for one presenter using fictional notes. It never sends messages.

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
- **Orbit** runs scoped graph context and chunk recall on every query. Graph
  presence ranks the chunks. Gemini selects buyer and builder roles and
  cites numbered sentences. The server takes each quote directly from the
  selected passage and checks each source, recipient and project.
  Two different sources are necessary for a match.
  With empty recall there is no opportunity. SQLite never searches for one.
  The map depicts proposed connections derived from passages. Select a node
  to inspect evidence. The trace lists actual retrieval types and IDs.
- **Promise** extracts commitments and explicit Pacific deadlines, puts
  dated obligations first and generates a recipient-specific preview. A
  short-lived handle authorizes a task. The unique database ID is independent
  of the model wording and conversation. A new discovery expires past handles.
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

Notes are limited to 4,000 characters. Retrieval is bounded to 20 hits per
search. Short, explicit English notes work best. Similar names can be
ambiguous. Use full names for corrections. The CLI correction expects a
leading subject as in the example. Dates need a full month, day, year, time
and Pacific zone for automatic scheduling. Read the quoted promise for other
formats. Matches are proposals and model output can vary. Review before copying.

If startup fails, run doctor and check the environment privately. Doctor checks
local configuration and SDK availability. A live query verifies access. For
indexing delays, wait and retry the identical note. For a failed request,
use Retry or ask again after checking the connection and quota. If a task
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
