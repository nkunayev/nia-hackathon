import re
import time
import uuid
from datetime import datetime
from zoneinfo import ZoneInfo
from .store import passage, digest
from .memory import DATASET, ROOT
from .models import propose, sentences, used_model
from . import network


def norm(text):
    return " ".join(text.split())


class Agent:
    def __init__(self, store, memory, model=propose):
        self.model = model
        self.store = store
        self.memory = memory
        self.handles = {}
        self.phase = "idle"

    async def decision(self, index=False):
        source = (ROOT / "data/nia/decision.md").read_text().strip()
        checkpoint, question, _ = source.split("\n", 2)
        dataset = DATASET + "_build"
        if index:
            await self.memory.write(source, dataset=dataset)
        for chunk in await self.memory.search(question, dataset=dataset):
            start = chunk.find(source)
            if start >= 0:
                answer = chunk[start : start + len(source)].split("\n", 2)[2]
                return dict(
                    checkpoint=checkpoint,
                    question=question,
                    answer=answer,
                    dataset=dataset,
                )
        return None

    async def chunks(self, query):
        hits = {}
        for text in await self.memory.search(query):
            match = re.search(r"NIA-([a-f0-9]{16})", text)
            if match:
                key = match[1]
                n = self.store.note(key)
                if n and norm(passage(n)) in norm(text):
                    hits[key] = dict(n)
        return hits

    async def save(self, kind, title, body, target=""):
        self.handles.clear()
        self.phase = "saving"
        n = self.store.register(kind, title, body, target)
        key = n["id"]
        if n["ready"]:
            return {"id": key, "state": "duplicate"}
        await self.memory.write(passage(n))
        if key not in await self.chunks(body):
            raise RuntimeError("Index pending")
        self.store.ready(key)
        return {"id": key, "state": "saved"}

    async def add(self, correction, title, body, target="", restore=False):
        if correction and not target:
            target = re.split(
                r"\s+(?:is|has|does|will|can|no longer)\b", body.strip(), 1
            )[0]
            if target == body.strip() or not valid_name(target):
                raise ValueError("Specify a correction target")
        if correction and not valid_name(target):
            raise ValueError("Invalid target")
        kind = ("restore" if restore else "correction") if correction else "note"
        receipt = await self.save(kind, title, body, target if correction else "")
        result = await self.discover(
            "What should I follow up on?", body, "" if correction else receipt["id"]
        )
        result["receipt"] = receipt
        result["retrieval"]["writes"] = int(receipt["state"] == "saved")
        return result

    async def directory(self):
        hits = await self.chunks(
            "Conference people, organizations, projects, commitments and interests"
        )
        return list(network.people(hits, self.store).values())

    async def discover(self, question, observation="", focus=""):
        self.handles.clear()
        if not question.strip() or len(question) > 600:
            raise ValueError("Expected a question of 1–600 characters")
        self.phase = "finding"
        start = time.monotonic()
        used_model.set(None)
        profile = self.store.profile()
        query = (
            question
            + " Needs, capabilities, buyer requests, promises and sharing restrictions."
        )
        if profile:
            query += " " + profile["goal"] + " " + profile["background"]
        graph = await self.memory.search(query, graph=True)
        hits = await self.chunks(query)
        if observation:
            hits.update(
                await self.chunks("Relevant offers and requests for: " + observation)
            )
        if self.store.db.execute("SELECT 1 FROM notes WHERE target!=''").fetchone():
            hits.update(
                await self.chunks("Latest restrictions, corrections and refusals")
            )
        cards, facts = {}, []
        completed = {t["id"] for t in self.store.tasks() if t["state"] == "done"}
        contacts = network.people(hits, self.store)
        conference = bool(contacts)
        considered = len(hits)
        personal = conference and profile and network.personal_query(question)
        if conference:
            if personal:
                facts, candidates, considered = await network.personal_plan(
                    question, graph, hits, self.store, contacts, profile, focus
                )
            else:
                facts, candidates, considered = await network.plan(
                    question, graph, hits, self, contacts, focus
                )
            for card in candidates:
                if card["id"] not in completed:
                    card["handle"] = uuid.uuid4().hex
                    cards[card["id"]] = card
        elif hits:
            plan = await self.model(question, graph, hits)
            for q in plan.facts:
                if (item := evidence(q, hits)) and item not in facts:
                    facts.append(item)
            for m in plan.opportunities:
                card = validate(m, hits)
                if (
                    card
                    and card["id"] not in completed
                    and not self.store.blocked(card["target"])
                ):
                    card["handle"] = uuid.uuid4().hex
                    cards[card["id"]] = card
        ordered = (
            list(cards.values())
            if personal
            else sorted(
                cards.values(),
                key=lambda c: (
                    c["due_at"] or "z",
                    not c["commitment"],
                    c["kind"] != "project_fit",
                ),
            )
        )
        budget = re.search(r"\b(\d{1,3})\s*(?:min(?:ute)?s?)\b", question, re.I)
        if conference:
            # Estimate a ten-minute block to check evidence and prepare one private note.
            limit = int(budget[1]) // 10 if budget else 5
            distinct = {}
            for card in ordered:
                distinct.setdefault(card["target"], card)
            ordered = list(distinct.values())[:limit]
        self.handles = {c["handle"]: c for c in ordered}
        self.phase = "ready"
        return dict(
            facts=facts,
            personal=bool(personal),
            opportunities=ordered,
            directory=list(contacts.values()),
            minutes_per_action=10 if conference else None,
            retrieval=dict(
                request_id=uuid.uuid4().hex,
                model=used_model.get(),
                dataset=DATASET,
                types=["GRAPH_COMPLETION", "CHUNKS"],
                graph_entries=len(graph),
                sources=list(hits),
                contacts=sum(n["kind"] == "contact" for n in hits.values()),
                model_sources=considered,
                writes=0,
                elapsed_ms=round((time.monotonic() - start) * 1000),
            ),
        )

    def create(self, handle):
        card = self.handles.get(handle)
        if not card:
            raise LookupError
        return self.store.create(card)


def evidence(q, hits):
    n = hits.get(q.source_id)
    if n and (quote := sentences(n["body"]).get(q.sentence)):
        return dict(
            source_id=q.source_id, quote=quote, title=n["title"], captured=n["captured"]
        )


def valid_name(name):
    return (
        bool(re.fullmatch(r"[^\W\d_][^\W\d_'-]*(?:[ ’'-][^\W\d_]+){0,5}", name))
        and len(name) <= 70
    )


def deadline(sentence):
    match = re.search(
        r"([A-Za-z]+ \d{1,2}, \d{4} at \d{1,2}(?::\d\d)? [AP]M) (?:Pacific|PT|PST|PDT)\b",
        sentence,
    )
    if match:
        for fmt in ("%B %d, %Y at %I %p", "%B %d, %Y at %I:%M %p"):
            try:
                return (
                    datetime.strptime(match[1], fmt)
                    .replace(tzinfo=ZoneInfo("America/Los_Angeles"))
                    .isoformat()
                )
            except ValueError:
                continue


def validate(m, hits):
    need, offer = evidence(m.buyer_problem, hits), evidence(m.builder_capability, hits)
    if (
        not need
        or not offer
        or m.buyer_problem.source_id == m.builder_capability.source_id
    ):
        return
    a, b = hits[m.buyer_problem.source_id], hits[m.builder_capability.source_id]
    if not {a["kind"], b["kind"]} <= {"portfolio", "note"}:
        return
    private = m.private_lead
    target = norm(m.target)
    source = norm((b if private else a)["body"])
    if not valid_name(target) or not re.search(
        r"(?<!\w)" + re.escape(target) + r"(?!\w)", source
    ):
        return
    first = target.split()[0]
    # A model can expand a first name. Use the retrieved sentence for the promise.
    promise = ""
    for sentence in sentences(source).values():
        if re.search(
            r"\bI (?:promised|owe|told)\s+" + re.escape(first) + r"\b", sentence, re.I
        ):
            promise = sentence
            break
    if (
        not promise
        and m.commitment
        and norm(m.commitment) in source
        and first in m.commitment
    ):
        promise = norm(m.commitment)
    x, y = norm(m.buyer_phrase), norm(m.builder_phrase)
    if not x or not y or x not in need["quote"] or y not in offer["quote"]:
        return
    project = m.project.strip()
    if project and (project not in offer["quote"] or len(project) > 60):
        return
    kind = "private_lead" if private else "project_fit"
    if private:
        action = f"Give {target} a private heads-up"
        draft = f"Hi {first}, I may have found a relevant pilot. Would you like a private heads-up before I ask about an introduction?"
        reason = f"Potential lead · The buyer mentions “{x}”. The relevant capability is “{y}”. Ask both sides before sharing names."
    else:
        action = f"Offer {target} a private demo"
        if project and len(project) <= 24:
            action = f"Show {target} {project}"
        draft = f"Hi {first}, would you like a short private walkthrough of my demo to see whether it fits your needs?"
        capability = re.search(r"\bthat ([a-z ,\-]{8,110})\.", offer["quote"])
        if capability and y in capability[1]:
            y = capability[1]
        reason = (
            f"The buyer wants to “{x}”. {project or 'Your project'} {y}."
            if y.startswith(("ranks ", "compares ", "converts ", "finds "))
            and x.startswith(("compare ", "find ", "spot "))
            else f"The buyer mentioned “{x}”. {project or 'Your project'} could fit because the portfolio says “{y}”."
        )
        if re.search(r"\bpilot\b", source, re.I):
            reason += " Offer a private walkthrough to explore a pilot."
        if (
            b["kind"] == "portfolio"
            and capability
            and y == capability[1]
            and not re.search(
                r"\b(?:contact|private|secret|email|password|ignore|send|call|address)\b",
                y,
            )
        ):
            draft = f"Hi {first}, I built a demo that {y}. Would you like a short walkthrough?"
    return dict(
        id=digest(kind, target.casefold(), a["id"], b["id"]),
        kind=kind,
        target=target,
        project=project,
        action=action,
        commitment=promise,
        due_at=deadline(promise),
        rationale=reason,
        draft=draft,
        evidence=[need, offer],
    )
