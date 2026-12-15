# NIA · Track 2 — Persistent Personal Agent

Agentic AI Hackathon 2.0 · December 15, 2026

[Repository](https://github.com/nkunayev/nia-hackathon) · branch
`codex/nia-hackathon` · [Setup](README.md) · [Demo](DEMO.md)

## Why this matters

After an event, a founder may remember a buyer but forget the promise
made to another builder. NIA connects the new conversation to earlier
work and commitments, explains the fit and lets the founder create a
follow-up without disclosing either party to the other.

## What to show

- **Thread** remembers a fictional portfolio and a separate conversation
  about a PDF conversion tool and permission limits.
- **Orbit** discovers two possible fits on receipt of a buyer note. The
  portfolio ranks quotes including freight. The buyer needs the full price
  after shipping. The buyer's PDF format also suggests a separate private
  lead. The clickable map opens exact source passages.
- **Promise** puts the December 17 demo before the undated heads-up.
  The user can edit a private draft, save a durable task and mark it done.
  An explicit correction withdraws the lead, invalidates old actions and
  pauses its task while leaving the demo available.

## Evidence from local runs

Cognee stores permanent graph memory. Every question calls scoped
`GRAPH_COMPLETION` with context only and `CHUNKS`. Gemini interprets
the returned evidence. FastEmbed runs locally. Removing a required source
in tests removes its match. Empty retrieval produces no recommendation.
The server reports outages and offers retry.

| Dataset | Observation |
| --- | --- |
| `nia_walkthrough1_life` | Two separate initial writes. Ready for a live buyer note. |
| `nia_showcase1_life` | The third note triggered both recommendations. A second process with only the generic question returned both again, three distinct sources and zero writes. One measured discovery took 6.423 seconds excluding interpreter startup. |
| `nia_check1_life` | Repeat load skipped both inputs. After correction, a separate query retrieved four sources with zero writes and only Maya remained actionable. |
| `nia_ui_trial2_life` | Created two local tasks. A correction paused Imani. A new conversation retained Maya, then manual completion persisted as done. |

In a separate inventory example, the buyer arrived before the builder.
NIA matched repeated stock records with duplicate inventory detection
without fabricating a deadline. The unrelated calendar did not become a
separate opportunity. A lone reading note produced no match.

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

All three implementation checkpoint IDs were verified locally against the
Codex session. The citation checkpoint includes two sessions. The earlier
CLI commit `cfb7ad4` has no checkpoint trailer.

```sh
entire checkpoint explain 01M9XWARV583YJ8DFZSV5JT3RE --short
source .venv/bin/activate
export NIA_SPACE=showcase1
python -m nia serve
```

Open [the local app](http://127.0.0.1:8000) and choose **Find connections**.
On a new machine, follow the setup and load instructions first.

## Verification and release

- `python -m pytest -q` passed 16 offline tests. `python -m pytest -q -m live`
  passed two real provider scenarios. `python -m pip check` passed.
- Playwright Chromium rehearsed saving a note, inspecting evidence, reviewing
  drafts, saving tasks, keyboard submission, fresh conversations, correction
  and completion. Checked 1280×800 and 390×844. A simulated 503 recovered
  on retry. Reset during a pending request discarded stale results.
- This single-user prototype needs live provider access. No external
  delivery, native Cognee training, public hosting or security certification
  is claimed. Snyk was unavailable. No unreviewed checkpoint text was ingested.
- **Operator before 4:30 PM Pacific** — inspect outgoing transcripts privately,
  push the reviewed branch and checkpoints, verify that judges can open the
  decision checkpoint and code, then submit the links to the organizers.
