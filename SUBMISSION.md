# NIA · Track 2 — Persistent Personal Agent

Agentic AI Hackathon 2.0 · December 15, 2026

[Repository branch](https://github.com/nkunayev/nia-hackathon/tree/codex/nia-hackathon) ·
[Entire decision](https://entire.com/gh/nkunayev/nia-hackathon/commit/0774060171db350babfd9d8ab0c305a501e9d23c) ·
[Setup](README.md) · [Demo](DEMO.md)

## Why this matters

Casey just moved to San Francisco, met 100 people and wants a first pilot.
NIA uses Casey’s own goal and projects to decide which conversations to revisit.
The user can inspect the evidence, save a private action and change permissions.

## How to verify

[Run the offline checks and fresh-process demo](README.md#verify-the-submission).
The conference import loads a [portfolio](data/nia/profile.txt), 100 fictional
[contact notes](data/nia/network.psv) and one permission update into
`nia_<space>_life`. Add [Leona’s note](examples/manufacturer.txt) during the demo.
The map, cited passages, local task creation and permission updates are visible
in the app. The optional development dataset is separate.

## What to show

- **My goal** lets Casey edit the current objective and background. Opening
  the profiled workspace runs a 30-minute plan. NIA budgets ten minutes per review.
- **For you** can surface a BadgeBee demo for a local event organizer and an
  opportunity to ask a manufacturing adviser for private feedback on QuoteKit.
  A new buyer conversation can turn a past project into a timely opportunity.
- **My commitments** keeps promises and saved tasks distinct from the goal
  ranking. Pausing a person suppresses recommendations and pauses open tasks.
  Two-person introductions remain available as a separate question.

## Evidence from local runs

Cognee stores permanent graph memory. Every question calls scoped
`GRAPH_COMPLETION` with context only and `CHUNKS`. Claude Haiku 5.5 is the primary model and Gemini is the fallback. NIA checks
the returned evidence. FastEmbed runs locally. Removing a required source
in tests removes its match. Empty retrieval produces no recommendation.
The server reports outages and offers retry.

| Dataset | Observation |
| --- | --- |
| `nia_sf_1797380150402_life` | Live Claude Haiku 5.5 with a warmed directory. The automated walkthrough took 83.95 seconds including an 11-second decision explanation window. Leona, Neil and Imani surfaced after one note. Neil’s task paused, Leona’s stayed open and a reload verified zero writes. |
| `nia_summit100_life` | 100 contact notes, one portfolio and one opt-out. One 30-minute plan retrieved 102 sources, compared 27 with Gemini, and returned three dated actions in 3.169 seconds with zero writes. |
| `nia_networklab_life` | A manufacturing note revealed three actions. Two tasks survived restart. Pausing Sana left Leona open. Restore and a second pause both worked. A fresh CLI process then retrieved 106 sources in 4.045 seconds with zero writes and returned only Leona and Imani. |
| `nia_walkthrough1_life` | Two separate initial writes. Ready for a live buyer note. |
| `nia_showcase1_life` | The third note triggered both recommendations. A second process with only the generic question returned both again, three distinct sources and zero writes. One measured discovery took 6.423 seconds excluding interpreter startup. |
| `nia_check1_life` | Repeat load skipped both inputs. After correction, a separate query retrieved four sources with zero writes and only Maya remained actionable. |
| `nia_ui_trial2_life` | Created two local tasks. A correction paused Imani. A new conversation retained Maya, then manual completion persisted as done. |

In a separate inventory example, the buyer arrived before the builder.
NIA matched repeated stock records with duplicate inventory detection
without fabricating a deadline. The unrelated calendar did not become a
separate opportunity. A lone reading note produced no match.

The personal feed uses graph source IDs to prioritize recalled passages.
After a new match, NIA shows the new quote alongside prior evidence.
**How was NIA built?** supports a separate optional checkpoint dataset
(`nia_<space>_life_build`). Only claim live checkpoint recall if the panel
shows “Recalled from” after indexing. The fallback is a local summary.

## Entire development evidence

- Initial checkpoint `01M9XVPZF8K5W6DDH1QE1FGYB1` was confirmed pushed by the operator.
- **Decision checkpoint** `01M9XWARV583YJ8DFZSV5JT3RE` on `0774060`.
  The first generic match attempt retrieved all three sources but validated
  zero opportunities. The model reversed the roles for a builder seeking a
  lead. We changed the schema to keep buyer and builder evidence distinct
  and tested the rejected reversal. [Decision and regression](DECISION.md).
- UI and corrections checkpoint `01M9XWW0FPQ4SKXKQK725DG3RA` on `7e6625d`.
- Citation fix `01M9XXRPW4ZCMJWTDY3SPFB4SA` on `36200d7`. Gemini expanded
  a first name inside a quote, losing a valid citation. It now selects
  numbered sentences and NIA copies the original text.

- Conference import and shortlisting `01M9XZP5KK3B323RZBBH1BPS5E` on `7374fa1`.
- Conditional commitment checks `01M9Y0H1PKJK2F7V2J8CRNK2S9` on `06b6550`.
- Interactive conference map `01M9Y0MBXGK85MJJ4REGAK54K5` on `acb9db6`.

The conference checkpoints were verified locally. The earlier CLI commit
`cfb7ad4` has no checkpoint trailer.

```sh
entire checkpoint explain 01M9XWARV583YJ8DFZSV5JT3RE
source .venv/bin/activate
NIA_SPACE=sf_demo python -m nia network
NIA_SPACE=sf_demo NIA_PORT=8747 python -m nia serve
```

Open [the personal demo](http://127.0.0.1:8747).

## Verification and release

- `python -m pytest -q` passed 26 offline tests. The older Gemini run of `python -m pytest -q -m live`
  passed two provider scenarios. `python -m pip check` passed.
- Playwright Chromium rehearsed saving a note, inspecting evidence, reviewing
  drafts, saving tasks, keyboard submission, fresh conversations, correction
  and completion. Checked 1280×800 and 390×844. Simulated 503 and 429 errors
  recovered on retry. Reset during a pending request discarded stale results.
- This single-user prototype needs live provider access. No external
  delivery, native Cognee training, public hosting or security certification
  is claimed. Snyk was unavailable. No unreviewed checkpoint text was ingested.
