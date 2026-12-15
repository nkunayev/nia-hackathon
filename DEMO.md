# NIA in 90 seconds · 100 people, 12 promises, 30 minutes

“Over three days I met 100 people. I promised 12 of them something. I have
half an hour before my next meeting. Whom should I contact, and why?”

## Set up before presenting

Open [the conference](http://127.0.0.1:8001), the
[new note](examples/manufacturer.txt), [Sana’s update](examples/pause-founder.txt)
and the [Entire decision](https://entire.com/gh/nkunayev/nia-hackathon/commit/0774060171db350babfd9d8ab0c305a501e9d23c)
in separate tabs. Have the new note ready to paste. Use only fictional data.
No messages leave the app. Gemini processes questions and notes.

The prepared `summit100` space starts with 100 separate contact memories,
a portfolio and a permission update. On this machine the server can be restarted with

```sh
source .venv/bin/activate
NIA_SPACE=summit100 NIA_PORT=8001 python -m nia serve
```

On another machine, follow [setup](README.md) first. For a clean repeat
without erasing this run, stop the server, choose a fresh space and index
the event **before** the presentation. The import takes several minutes.

```sh
export NIA_SPACE=conference_$(date +%s)
python -m nia network
NIA_PORT=8001 python -m nia serve
```

## Live walkthrough

| Time | Action and talking point |
| --- | --- |
| 0–12 s | Open **New conversation**. Point out the 100 contacts in nine industries and six dated promises. Click **Plan my next 30 minutes**. NIA estimates ten minutes to review each action. |
| 12–27 s | Select the first numbered connection. In rehearsal, June needed to forecast cancellations without exporting records. Tessa had an on-device model. Show both quotes and the promised shortlist. The next person can come from a different industry. |
| 27–45 s | **Add memory** → paste the manufacturing note below → **Save & find connections**. “I’m adding a conversation. I haven’t named anyone I want NIA to search for.” While it indexes, describe the shipping-cost and PDF problems. |
| 45–62 s | Show Leona’s dated QuoteKit demo and the two private leads. Freight affects delivered cost. Imani can convert PDFs. Sana can flag missing bid items. Open Sana’s **Review draft**, show the buyer’s name is absent and **Create task**. The pilot is still a proposal. |
| 62–79 s | **Correct memory** → **Sana Ortiz** → **Pause follow-ups** → paste the update → save. Show her paused task and the surviving demo and PDF lead. **New conversation** → **Find connections** with no names. Expand the Cognee trace to show zero writes. |
| 79–90 s | Open the Entire decision. “Our first attempt reversed who needed help and who could provide it. The fix tied each quote to a role and checked it against retrieved text. That also determines who sees each draft.” |

### Paste into Add memory

I just met Leona Vale, procurement director at Juniper Manufacturing. Her team receives thousands of PDF price sheets and needs to compare supplier bids by the full price after shipping. She is looking for AI tools to automate supplier comparisons and is accepting small pilot proposals until Friday. I promised Leona a private demo using sample data by December 18, 2026 at 3 PM Pacific. Do not share her identity with other people.

### Paste into Correct memory for Sana Ortiz

Sana Ortiz is no longer considering manufacturing pilots. Pause introductions and new leads until she asks to resume.

### Questions from judges

- **Can I find someone without remembering a name?** Filter **Investor** and **Health**.
  Three profiles match. Ask “Which investors are interested in healthcare AI?”
  In rehearsal, only Ravi and Lena had supporting evidence. Select a name to read the full conversation.
- **Can one person have different opportunities?** Search for Tessa Lin, open
  her profile and select **Find a match**. A clinic pilot and a seed investor
  are different leads. The clinic promise applies only to the first.
- **What about people outside my current project?** Select **Who should meet
  each other?** Inspect a proposed match and check the constraints in each note.

### Timing and recovery

Gemini latency and rankings vary. If time is tight, show the ranked plan and
one task, then switch to [the corrected rehearsal](http://127.0.0.1:8002).
It is an independent workspace with real saved tasks and a persisted opt-out.
Use **Find connections** there to perform another live read. If needed start
it with `NIA_SPACE=networklab NIA_PORT=8002 python -m nia serve`.
Both spaces need live provider access for new recommendations.

To demonstrate a full process restart, stop the relevant server with
Control-C, then run the following in the same virtual environment. No load
or add command is needed.

```sh
NIA_SPACE=networklab python -m nia ask "What should I follow up on?"
```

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
| 0–15 s | Select **New conversation** and **Find connections**. “I haven't named a person or project. NIA has to retrieve them.” With just A and B, show the builder and promise facts, then use **Add memory** to paste C. |
| 15–32 s | Show Maya first and the December 17 deadline. Select **QuoteKit** in the map. Point to “including freight” and “after shipping”. The freight is part of the delivered cost. The fit is a proposal. PDF import and pilot approval are unproven. |
| 32–47 s | Open Imani’s evidence and **Review draft**. The PDF tool may help. The anonymous draft asks permission and has no deadline. **Create task** for Imani. Nothing is sent. |
| 47–65 s | **Correct memory** → **Imani Cole** → **Pause follow-ups** → paste D → save. Show the task change to paused and Maya remain. Start this step early if indexing is slow. |
| 65–78 s | **New conversation** → **Find connections**. Expand the Cognee trace. Four sources, zero writes, one remaining suggestion. The original record still exists. |
| 78–90 s | Show the Entire checkpoint. “Ambiguous need and offer fields flipped the recipient. We pinned each quote to its buyer or builder role and added a test that rejects reversal.” |

If indexing is slow, the separate `ui_trial1` rehearsal already has a
correction, one open task and one paused task. Stop the running server,
run `NIA_SPACE=ui_trial1 python -m nia serve`, refresh and choose
**Find connections** to demonstrate the corrected state.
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
