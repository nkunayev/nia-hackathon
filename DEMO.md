# NIA in 90 seconds · My first pilot in San Francisco

“I just moved to San Francisco. I met a hundred people in three days.
I built two products. Which conversations could get me my first pilot?”

## Before the clock

Follow [setup](README.md#conference-demo) in a fresh space. Let all 102 sources
finish indexing. Keep [the new note](examples/manufacturer.txt) and the
[Entire decision](https://entire.com/gh/nkunayev/nia-hackathon/commit/0774060171db350babfd9d8ab0c305a501e9d23c)
open. Use fictional data only. To warm local embeddings, open the directory
at [people](http://127.0.0.1:8747/api/people) once before presenting.
The live ranking starts when you open [NIA](http://127.0.0.1:8747).

On the presentation machine, the [clean start](http://127.0.0.1:8747)
and [corrected backup](http://127.0.0.1:8746) are separate workspaces.
Open both before going on stage. Paste Leona’s note only into the clean start,
once. If time runs short, switch to the backup after showing the new match.

## Walkthrough

| Time | Show and say |
| --- | --- |
| 0–15 s | Open NIA. Point to Casey’s goal and **You**. “I have 30 minutes. NIA looks for opportunities for my projects while keeping the promises I owe separate.” |
| 15–27 s | Select a numbered connection. Dina needs check-in software and Casey built BadgeBee. Show the original quotes. Review Neil’s private draft about getting feedback on QuoteKit and create his task. |
| 27–48 s | **Add conversation** → paste the manufacturing note → save. “I never told NIA which project to search for. Leona needs full costs after shipping. My portfolio describes the same thing as delivered cost including freight.” |
| 48–56 s | Inspect the Leona and QuoteKit evidence and save the demo task. This is a potential pilot. No deal is agreed and no message was sent. |
| 56–72 s | **Update relationship** → Neil Hart → **Pause follow-ups**. Paste the update below. Show his paused task and the surviving Leona opportunity. |
| 72–79 s | Reload. Expand the Cognee trace. Show zero writes and verify that the permission and tasks persisted. |
| 79–90 s | Switch to the Entire decision. “We caught reversed buyer and builder roles. Now NIA checks the recipient and copies the evidence directly from the original note.” |

### New conversation

I just met Leona Vale, procurement director at Juniper Manufacturing. Her team receives thousands of PDF price sheets and needs to compare supplier bids by the full price after shipping. She is looking for AI tools to automate supplier comparisons and is accepting small pilot proposals until Friday. I promised Leona a private demo using sample data by December 18, 2026 at 3 PM Pacific. Do not share her identity with other people.

### Relationship update

Neil Hart asked me to pause all follow-ups until further notice.

### Recovery

Live rankings and latency vary. If Neil is absent, use another suggested
advisor or Dina for the saved task and apply the fictional pause to that same
person. If behind schedule, skip the draft walkthrough. Keep the fresh start.
Show Leona’s recommendation and its recalled quote again without re-entering
the note. A saved task alone does not establish recall. Use the prepared corrected workspace for a separate replay.
**Edit profile** allows a judge to change the goal. **Who should meet each
other?** still works as an explicit question. Keep that for Q&A.

## Short fallback · two earlier memories

“At a networking event I made two promises. One new conversation gave me a
reason to act on both. Watch what changes when one person opts out.”

### Prepare the small demo

This machine has two private, uncorrected spaces. **showcase1** has the
three fictional sources for a fast live search. **walkthrough1** has only
the first two. Use the latter to show automatic discovery after adding C.
No real data or messages are needed. Keep the checkpoint open in a separate
tab after privately inspecting and pushing the reviewed work.

If the server is running, open [NIA](http://127.0.0.1:8000). Otherwise run

```sh
source .venv/bin/activate
export NIA_SPACE=showcase1
python -m nia serve
```

For a fresh rehearsal or a separate checkout, stop the server and run

```sh
source .venv/bin/activate
export NIA_SPACE=demo_$(date +%s)
python -m nia load
python -m nia ask "What did I build, and what did I promise the other builder?"
python -m nia add examples/buyer.txt
python -m nia serve
```

Omit the add command to paste C on stage. Indexing can take longer than
the presentation segment. Prefer the preloaded path on unreliable Wi-Fi.
Even the preloaded path needs live Gemini access.

### On stage

| Time | Do and say |
| --- | --- |
| 0–15 s | Select **Back to overview** and **Discover opportunities**. “I haven't named a person or project. NIA has to retrieve them.” With just A and B, show the builder and promise facts, then use **Add conversation** to paste C. |
| 15–32 s | Show Maya first and the December 17 deadline. Select **QuoteKit** in the map. Point to “including freight” and “after shipping”. The freight is part of the delivered cost. The fit is a proposal. PDF import and pilot approval are unproven. |
| 32–47 s | Open Imani’s evidence and **Review draft**. The PDF tool may help. The anonymous draft asks permission and has no deadline. **Create task** for Imani. Nothing is sent. |
| 47–65 s | **Update relationship** → **Imani Cole** → **Pause follow-ups** → paste D → save. Show the task change to paused and Maya remain. Start this step early if indexing is slow. |
| 65–78 s | **Back to overview** → **Discover opportunities**. Expand the Cognee trace. Four sources, zero writes, one remaining suggestion. The original record still exists. |
| 78–90 s | Show the Entire checkpoint. “Ambiguous need and offer fields flipped the recipient. We pinned each quote to its buyer or builder role and added a test that rejects reversal.” |

If indexing is slow, the separate `ui_trial1` rehearsal already has a
correction, one open task and one paused task. Stop the running server,
run `NIA_SPACE=ui_trial1 python -m nia serve`, refresh and choose
**Discover opportunities** to demonstrate the corrected state.
Run one server per space. A real correction changes the presentation
space. For another run choose a fresh space as above.

### Fresh-process proof

Stop the server. Keep the same space. A new Python interpreter runs each
command. Do not load again between questions. Use a rehearsal space for
the correction. If the server is down, the CLI still requires Gemini.

```sh
python -m nia ask "What should I follow up on?"
python -m nia correct examples/correction.txt
python -m nia ask "What should I follow up on?"
entire checkpoint explain 01M9XWARV583YJ8DFZSV5JT3RE --short
```

## Before sharing

In a private terminal, run `entire checkpoint list --outgoing` and review
each checkpoint locally with `entire checkpoint explain ID --full`.
For a checkpoint with multiple sessions, inspect each separately with
`--session-index 0`, `--session-index 1` and so on. Do not paste transcripts
into public materials. After review, push the feature branch to origin and
open the decision checkpoint in Entire to verify access before submitting.

## Exact fictional sources

### [A · Portfolio](data/nia/profile.txt)

My name is Casey. I built QuoteKit, a demo that ranks supplier quotes by total delivered cost, including freight. I can show it with sample data. I want to find a purchasing team willing to pilot it. I also built BadgeBee for event check-in.

### [B · Earlier conversation](data/nia/conversation.txt)

I met Imani Cole, an independent engineer. Imani built a tool that converts PDF price sheets into spreadsheets. She wants to test it with a purchasing team. I promised Imani a private heads-up if I found a relevant pilot. I must ask both sides before sharing names or contact details.

### [C · New buyer](examples/buyer.txt)

I met Maya Chen at Cedar Supply. Her purchasing team receives supplier bids as PDF price sheets and needs to compare the full price after shipping. Maya is open to a small pilot. I promised Maya a relevant demo by December 17, 2026 at 5 PM Pacific.

### [D · Correction](examples/correction.txt)

Imani Cole is no longer accepting introductions or pilot leads. Do not suggest her for any introductions or pilot leads until I explicitly change this.
