import asyncio
from collections import Counter
import pytest
from nia import network
from nia.agent import Agent
from nia.store import Store


class Conference:
    def __init__(self):
        self.docs = []

    async def write(self, data):
        self.docs.extend(data if isinstance(data, list) else [data])

    async def search(self, query, graph=False):
        if graph:
            return []
        return sorted(
            self.docs,
            key=lambda text: not any(
                name in text
                for name in (
                    "Nico Alvarez",
                    "Tessa Lin",
                    "Dylan Kim",
                    "Priya Nair",
                    "Ian Shah",
                    "Mae Chen",
                )
            ),
        )


@pytest.fixture
def conference(tmp_path):
    agent = Agent(Store(tmp_path), Conference())
    asyncio.run(network.load_network(agent, lambda _: None))
    return agent


def test_people_come_from_memory(conference):
    rows = asyncio.run(conference.directory())
    assert len(rows) == len({p["name"] for p in rows}) == 100
    assert Counter(p["role"] for p in rows) == dict(
        Founder=25,
        Engineer=20,
        Investor=15,
        Buyer=15,
        Recruiter=10,
        Expert=10,
        Organizer=5,
    )
    assert sum(bool(p["commitment"]) for p in rows) == 12
    assert [p["name"] for p in rows if p["paused"]] == ["Mae Chen"]
    assert asyncio.run(network.load_network(conference, lambda _: None))["saved"] == 0
    conference.memory.docs.clear()
    assert not asyncio.run(conference.directory())
    assert not asyncio.run(conference.discover("What next?"))["opportunities"]


def test_rank_budget_and_consent(conference, monkeypatch):
    async def choose(prompt, data, schema):
        lines = {s: i for r in data["records"] for i, s in r["lines"].items()}
        assert not any(r["person"] == "Mae Chen" for r in data["records"])

        def sentence(text):
            return next(i for s, i in lines.items() if s.startswith(text))

        def pair(a, b):
            return network.Pair(
                need=sentence(a), offer=sentence(b), requester="", project=""
            )

        return schema(
            pairs=[
                pair("Dana runs", "Nico built"),
                pair("June manages", "Tessa built"),
                pair("Grace needs", "Dylan built"),
                pair("Ian needs", "Priya built"),
                pair("June manages", "June manages"),
            ],
        )

    monkeypatch.setattr(network, "generate", choose)

    def ask():
        return asyncio.run(conference.discover("I have 30 minutes today"))

    result = ask()
    assert not result["facts"] and result["retrieval"]["contacts"] == 100
    cards = result["opportunities"]
    assert [c["target"] for c in cards] == ["June Park", "Dana Brooks", "Grace Wong"]
    first = cards[0]
    assert "Tessa" not in first["draft"]
    conference.create(first["handle"])
    asyncio.run(
        conference.save("correction", "Permission", "Tessa Lin declined", "Tessa Lin")
    )
    assert conference.store.tasks()[0]["state"] == "paused"
    with pytest.raises(LookupError):
        conference.create(first["handle"])
    with pytest.raises(LookupError):
        conference.store.create(first)
