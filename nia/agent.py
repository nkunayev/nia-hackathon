import re
import time
import uuid
from datetime import datetime
from zoneinfo import ZoneInfo
from .store import passage, digest
from .memory import DATASET
from .models import propose


def norm(text):
    return " ".join(text.split())


class Agent:
    def __init__(self, store, memory, model=propose):
        self.model = model
        self.store = store
        self.memory = memory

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
        n = self.store.register(kind, title, body, target)
        key = n["id"]
        if n["ready"]:
            return {"id": key, "state": "duplicate"}
        await self.memory.write(passage(n))
        if key not in await self.chunks(body):
            raise RuntimeError("Index pending")
        self.store.ready(key)
        return {"id": key, "state": "saved"}

    async def add(self, correction, title, body, target=""):
        if correction and not target:
            target = re.split(
                r"\s+(?:is|has|does|will|can|no longer)\b", body.strip(), 1
            )[0]
            if target == body.strip() or not valid_name(target):
                raise ValueError("Specify a correction target")
        receipt = await self.save(
            "correction" if correction else "note", title, body, target
        )
        result = await self.discover("What should I follow up on?", body)
        result["receipt"] = receipt
        result["retrieval"]["writes"] = int(receipt["state"] == "saved")
        return result

    async def discover(self, question, observation=""):
        start = time.monotonic()
        query = (
            question
            + " Needs, capabilities, buyer requests, promises and sharing restrictions."
        )
        graph = await self.memory.search(query, graph=True)
        hits = await self.chunks(query)
        if observation:
            hits.update(
                await self.chunks("Relevant offers and requests for: " + observation)
            )
        if self.store.blocks():
            hits.update(
                await self.chunks("Latest restrictions, corrections and refusals")
            )
        cards, facts = {}, []
        if hits:
            plan = await self.model(question, graph, hits)
            for q in plan.facts:
                if item := evidence(q, hits):
                    facts.append(item)
            for m in plan.opportunities:
                card = validate(m, hits)
                if card and not self.store.blocked(card["target"]):
                    cards[card["id"]] = card
        ordered = sorted(
            cards.values(),
            key=lambda c: (c["due_at"] or "z", not c["commitment"], c["kind"]),
        )
        return dict(
            facts=facts,
            opportunities=ordered,
            retrieval=dict(
                request_id=uuid.uuid4().hex,
                dataset=DATASET,
                types=["GRAPH_COMPLETION", "CHUNKS"],
                graph_entries=len(graph),
                sources=list(hits),
                writes=0,
                elapsed_ms=round((time.monotonic() - start) * 1000),
            ),
        )


def evidence(q, hits):
    n = hits.get(q.source_id)
    quote = norm(q.quote)
    if n and len(quote) >= 5 and quote in norm(n["body"]):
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
    if "correction" in (a["kind"], b["kind"]):
        return
    private = m.private_lead
    target = norm(m.target)
    source = norm((b if private else a)["body"])
    if not valid_name(target) or not re.search(
        r"(?<!\w)" + re.escape(target) + r"(?!\w)", source
    ):
        return
    first = target.split()[0]
    promise = norm(m.commitment)
    if promise and (promise not in source or first not in promise):
        return
    # Keep a stated deadline even when the model shortened the commitment.
    for sentence in re.split(r"(?<=[.!?])\s+", source):
        if re.search(r"\bI promised\s+" + re.escape(first) + r"\b", sentence, re.I):
            promise = sentence
            break
    x, y = norm(m.buyer_phrase), norm(m.builder_phrase)
    if not x or not y or x not in need["quote"] or y not in offer["quote"]:
        return
    project = m.project.strip()
    if project and (project not in offer["quote"] or len(project) > 60):
        return
    kind = "private_lead" if private else "project_fit"
    action = (
        f"Give {target} a private heads-up" if private else f"Follow up with {target}"
    )
    if private:
        draft = f"Hi {first}, I may have found a relevant pilot. Would you like a private heads-up before I ask about an introduction?"
        reason = f"Potential lead only. The buyer mentions “{x}”, which could fit {first}’s work on “{y}”. Keep both sides anonymous until they consent."
    else:
        draft = f"Hi {first}, would you like a short private walkthrough of my demo to see whether it fits your needs?"
        capability = re.search(r"\bthat ([a-z ,\-]{8,110})\.", offer["quote"])
        if capability and y in capability[1]:
            y = capability[1]
        reason = f"“{x}” matches what {project or 'your project'} does — “{y}”. Offer a private demo to explore a pilot."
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
