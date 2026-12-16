import asyncio
from collections import Counter
import httpx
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


def test_offer_must_support_condition(conference):
    contacts = {p["name"]: p for p in asyncio.run(conference.directory())}
    promise = contacts["Tessa Lin"]["commitment"]
    assert network.supports_condition(promise, contacts["June Park"]["note"])
    assert not network.supports_condition(promise, contacts["Ravi Desai"]["note"])


def test_rank_budget_and_consent(conference, monkeypatch):
    async def choose(prompt, data, schema):
        lines = {s: i for r in data["records"] for i, s in r["lines"].items()}
        assert not any(r["person"] == "Mae Chen" for r in data["records"])

        def sentence(text):
            return next(i for s, i in lines.items() if s.startswith(text))

        def pair(a, b):
            return network.Pair(
                need=sentence(a),
                offer=sentence(b),
                requester="",
                provider="",
                project="",
                commitments=[
                    i for s, i in lines.items() if s.startswith("I promised ")
                ],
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
    assert [c["target"] for c in cards] == ["June Park", "Nico Alvarez", "Grace Wong"]
    assert "I promised Dana" in cards[1]["commitment"]
    assert "Dana" not in cards[1]["draft"]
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


def test_new_offer_matches_a_prior_need(conference, monkeypatch):
    async def choose(prompt, data, schema):
        lines = {s: i for r in data["records"] for i, s in r["lines"].items()}

        def sentence(text):
            return next(i for s, i in lines.items() if s.startswith(text))

        assert sum(r["focus"] for r in data["records"]) == 1
        return schema(
            pairs=[
                network.Pair(
                    need=sentence("June manages"),
                    offer=sentence("Rae Hsu built"),
                    requester="",
                    provider=name,
                    project="",
                    commitments=[sentence("I promised June"), 999],
                )
                for name in ["Rae Hsu", "Rae H", "Missing Name"]
            ]
        )

    monkeypatch.setattr(network, "generate", choose)
    result = asyncio.run(
        conference.add(
            False,
            "New builder",
            "Rae Hsu built a tool to predict clinic cancellations.",
        )
    )
    (card,) = result["opportunities"]
    assert card["participants"] == ["June Park", "Rae Hsu"]
    assert card["due_at"] == "2026-12-16T10:00:00-08:00"
    assert "Rae" not in card["draft"]
    assert len(result["directory"]) == 100
    again = asyncio.run(conference.discover("What should I follow up on?"))
    assert not again["retrieval"]["writes"]
    assert [c["id"] for c in again["opportunities"]] == [card["id"]]
    asyncio.run(conference.save("correction", "Pause", "Rae Hsu declined.", "Rae Hsu"))
    assert not asyncio.run(conference.discover("What should I follow up on?"))[
        "opportunities"
    ]


def test_retry_rate_limit(monkeypatch):
    from nia import models

    delays = []

    async def sleep(delay):
        delays.append(delay)

    async def post(self, url, **kwargs):
        if not delays:
            return httpx.Response(
                429, json={"error": {"details": [{"retryDelay": "8.25s"}]}}
            )
        return httpx.Response(
            200,
            request=httpx.Request("POST", url),
            json={"candidates": [{"content": {"parts": [{"text": '{"facts":[]}'}]}}]},
        )

    monkeypatch.setenv("LLM_MODEL", "test")
    monkeypatch.setenv("LLM_API_KEY", "test")
    monkeypatch.setattr(httpx.AsyncClient, "post", post)
    monkeypatch.setattr(asyncio, "sleep", sleep)
    assert not asyncio.run(models.generate("test", {}, network.Answer)).facts
    assert delays == [9]
    assert (
        models.retry_seconds(httpx.Response(429, headers={"Retry-After": "25"})) == 25
    )
    assert models.retry_seconds(httpx.Response(429, text="invalid")) == 5


def test_personal_goal_and_private_evidence(conference, monkeypatch):
    conference.store.set_profile("New to SF", "Find customers for my software")

    async def choose(prompt, data, schema):
        assert data["profile"]["goal"] == "Find customers for my software"
        assert not any(r["name"] == "Mae Chen" for r in data["records"])
        lines = {s: i for r in data["records"] for i, s in r["lines"].items()}

        def ref(text):
            return next(i for s, i in lines.items() if text in s)

        def choice(name, contact, project, benefit, trigger=0):
            return network.Opportunity(
                name=name,
                contact=ref(contact),
                portfolio=ref(project),
                project=project,
                benefit=benefit,
                trigger=trigger,
            )

        choices = [
            choice("Dina Young", "Dina needs", "BadgeBee", "customer"),
            choice("Wrong Person", "Dina needs", "BadgeBee", "customer"),
            choice("June Park", "June manages", "BadgeBee", "customer", 99999),
        ]
        if "Neil Hart" in [r["name"] for r in data["records"]]:
            choices.insert(
                0,
                choice(
                    "Neil Hart", "Neil advises", "QuoteKit", "advice", ref("Leona Vale")
                ),
            )
        return schema(choices=choices)

    monkeypatch.setattr(network, "generate", choose)
    result = asyncio.run(
        conference.add(False, "Buyer", "Leona Vale needs procurement tools.")
    )
    neil, dina = result["opportunities"]
    assert result["personal"] and neil["target"] == "Neil Hart" and not neil["due_at"]
    assert neil["evidence"][2]["source_id"] == result["receipt"]["id"]
    assert "Leona" not in neil["draft"]
    assert dina["target"] == "Dina Young" and dina["due_at"]
    conference.create(neil["handle"])
    remaining = asyncio.run(
        conference.add(True, "Pause", "Neil Hart is unavailable.", "Neil Hart")
    )
    assert conference.store.tasks()[0]["state"] == "paused"
    assert [o["target"] for o in remaining["opportunities"]] == ["Dina Young"]
    assert not network.personal_query("Who should meet each other?")


def test_graph_prioritizes_verified_contacts(conference, monkeypatch):
    conference.store.set_profile("Builder", "Find customers")
    search = conference.memory.search
    dina = next(doc for doc in conference.memory.docs if "Dina Young" in doc)

    async def recall(query, graph=False):
        return [dina, "unverified"] if graph else await search(query)

    async def choose(prompt, data, schema):
        contacts = [r for r in data["records"] if r["name"]]
        assert contacts[0]["name"] == "Dina Young"
        assert sum(r["graph_recalled"] for r in contacts) == 1
        return schema(choices=[])

    monkeypatch.setattr(conference.memory, "search", recall)
    monkeypatch.setattr(network, "generate", choose)
    assert asyncio.run(conference.discover("What should I follow up on?"))["personal"]
