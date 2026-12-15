import asyncio
import pytest
from nia.agent import Agent, validate
from nia.memory import ROOT
from nia.models import Discovery, Match, Quote
from nia.store import Store, passage


class Recall:
    def __init__(self):
        self.docs = []

    async def write(self, body):
        self.docs.append(body)

    async def search(self, question, graph=False):
        return [question] if graph else self.docs


@pytest.fixture
def agent(tmp_path):
    store, memory = Store(tmp_path), Recall()
    for file in (
        "data/nia/profile.txt",
        "data/nia/conversation.txt",
        "examples/buyer.txt",
    ):
        n = store.register("note", file, (ROOT / file).read_text())
        store.ready(n["id"])
        memory.docs.append(passage(n))
    a, b, c = [doc[4:20] for doc in memory.docs]

    def quote(key, i):
        return Quote(
            source_id=key, quote=store.note(key)["body"].split(". ")[i].rstrip(".")
        )

    async def propose(*args):
        return Discovery(
            facts=[],
            opportunities=[
                Match(
                    private_lead=False,
                    target="Maya Chen",
                    project="QuoteKit",
                    buyer_problem=quote(c, 1),
                    builder_capability=quote(a, 1),
                    commitment=quote(c, 3).quote,
                    buyer_phrase="after shipping",
                    builder_phrase="including freight",
                ),
                Match(
                    private_lead=True,
                    target="Imani Cole",
                    project="",
                    buyer_problem=quote(c, 1),
                    builder_capability=quote(b, 1),
                    commitment=quote(b, 3).quote,
                    buyer_phrase="PDF price sheets",
                    builder_phrase="PDF price sheets",
                ),
            ],
        )

    return Agent(store, memory, propose)


@pytest.mark.parametrize(
    "omit,expected", [(0, ["Imani Cole"]), (1, ["Maya Chen"]), (2, [])]
)
def test_withhold(agent, omit, expected):
    agent.memory.docs.pop(omit)
    assert [
        c["target"] for c in asyncio.run(agent.discover("Next?"))["opportunities"]
    ] == expected


def test_echo_is_not_evidence(agent):
    question = " ".join(agent.memory.docs)
    agent.memory.docs.clear()
    result = asyncio.run(agent.discover(question))
    assert result["retrieval"]["graph_entries"] == 1
    assert not result["opportunities"] and not result["retrieval"]["sources"]


def test_grounding(agent):
    hits = asyncio.run(agent.chunks("next"))
    m = asyncio.run(agent.model()).opportunities[0]
    for field, value in (
        ("target", "Someone Else"),
        ("commitment", "I promised Maya Friday"),
        ("project", "Imaginary"),
        ("builder_capability", m.buyer_problem),
        ("buyer_problem", Quote(source_id="invented", quote=m.buyer_problem.quote)),
        ("buyer_problem", Quote(source_id=m.buyer_problem.source_id, quote="made up")),
    ):
        assert validate(m.model_copy(update={field: value}), hits) is None
    a, b = asyncio.run(agent.discover("Next?"))["opportunities"]
    assert a["due_at"] == "2026-12-17T17:00:00-08:00" and not b["due_at"]
    assert "Imani" not in a["draft"]
    assert not any(word in b["draft"] for word in ("Maya", "Cedar", "PDF"))


def test_reversed_lead_is_rejected(agent):
    lead = asyncio.run(agent.model()).opportunities[1]
    lead.buyer_problem, lead.builder_capability = (
        lead.builder_capability,
        lead.buyer_problem,
    )
    lead.buyer_phrase, lead.builder_phrase = lead.builder_phrase, lead.buyer_phrase
    lead.commitment = ""
    assert validate(lead, asyncio.run(agent.chunks("follow up"))) is None
