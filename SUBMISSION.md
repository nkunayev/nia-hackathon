# NIA · Track 2 — Persistent Personal Agent

Agentic AI Hackathon 2.0 · December 15, 2026

[Repository branch](https://github.com/nkunayev/nia-hackathon/tree/codex/nia-hackathon) ·
[Entire decision](https://entire.com/gh/nkunayev/nia-hackathon/commit/0774060171db350babfd9d8ab0c305a501e9d23c) ·
[Setup](README.md) · [Demo](DEMO.md)

## Why this matters

A founder leaves a three-day conference with 100 contacts, 12 promises
and half an hour to follow up. NIA finds a short list of people to contact
first, shows the original evidence and prepares a private next step. One
new buyer conversation can unlock several earlier commitments.

## What to show

- **Thread** lets you search 100 fictional conference profiles across nine
  industries. Explore a person’s needs, offers and limits from their original note.
- **Orbit** pairs a clinic with a scheduling founder, a warehouse with a
  robotics builder and a software company with a cloud cost specialist.
  When a new manufacturing request arrives, it can surface a freight-aware
  demo, a PDF converter and a bid comparison tool from three earlier sources.
- **Promise** sorts supported commitments by deadline. Ten minutes per
  review gives three actions in half an hour. The user can inspect both
  sources, edit a private draft and save a durable task. Pausing someone
  removes affected matches and pauses their tasks across conversations.

## Evidence from local runs

Cognee stores permanent graph memory. Every question calls scoped
`GRAPH_COMPLETION` with context only and `CHUNKS`. Gemini interprets
the returned evidence. FastEmbed runs locally. Removing a required source
in tests removes its match. Empty retrieval produces no recommendation.
The server reports outages and offers retry.

| Dataset | Observation |
| --- | --- |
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
entire checkpoint explain 01M9XWARV583YJ8DFZSV5JT3RE --short
source .venv/bin/activate
NIA_SPACE=summit100 NIA_PORT=8001 python -m nia serve
```

Open [the conference](http://127.0.0.1:8001) and choose **Plan my next 30 minutes**.
On a new machine, follow the setup and load instructions first.

## Verification and release

- `python -m pytest -q` passed 21 offline tests. `python -m pytest -q -m live`
  passed two real provider scenarios. `python -m pip check` passed.
- Playwright Chromium rehearsed saving a note, inspecting evidence, reviewing
  drafts, saving tasks, keyboard submission, fresh conversations, correction
  and completion. Checked 1280×800 and 390×844. Simulated 503 and 429 errors
  recovered on retry. Reset during a pending request discarded stale results.
- This single-user prototype needs live provider access. No external
  delivery, native Cognee training, public hosting or security certification
  is claimed. Snyk was unavailable. No unreviewed checkpoint text was ingested.
- **Operator before 4:30 PM Pacific** — inspect outgoing transcripts privately,
  push the reviewed branch and checkpoints, verify that judges can open the
  decision checkpoint and code, then submit the links to the organizers.
