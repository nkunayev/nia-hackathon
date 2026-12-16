import asyncio
from uuid import uuid4
from fastapi.testclient import TestClient
from nia.app import create_app
import pytest
from nia.agent import Agent, validate
from nia.memory import ROOT
from nia.models import Discovery, Match, Citation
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

    async def propose(*args):
        return Discovery(
            facts=[
                Citation(source_id=a, sentence=2),
                Citation(source_id=b, sentence=4),
            ],
            opportunities=[
                Match(
                    private_lead=False,
                    target="Maya Chen",
                    project="QuoteKit",
                    buyer_problem=Citation(source_id=c, sentence=2),
                    builder_capability=Citation(source_id=a, sentence=2),
                    commitment="",
                    buyer_phrase="after shipping",
                    builder_phrase="including freight",
                ),
                Match(
                    private_lead=True,
                    target="Imani Cole",
                    project="",
                    buyer_problem=Citation(source_id=c, sentence=2),
                    builder_capability=Citation(source_id=b, sentence=2),
                    commitment="",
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
    question = agent.memory.docs[-1]
    agent.memory.docs.clear()
    result = asyncio.run(agent.discover(question))
    assert result["retrieval"]["graph_entries"] == 1
    assert not result["opportunities"] and not result["retrieval"]["sources"]


def test_citations_select_the_original_sentence(agent):
    agent.memory.docs.pop()
    result = asyncio.run(agent.discover("What did I build and promise?"))
    assert [item["quote"] for item in result["facts"]] == [
        "I built QuoteKit, a demo that ranks supplier quotes by total delivered cost, including freight.",
        "I promised Imani a private heads-up if I found a relevant pilot.",
    ]
    agent.memory.docs.pop()
    assert len(asyncio.run(agent.discover("What did I promise?"))["facts"]) == 1


def test_grounding(agent):
    hits = asyncio.run(agent.chunks("next"))
    m = asyncio.run(agent.model()).opportunities[0]
    for field, value in (
        ("target", "Someone Else"),
        ("project", "Imaginary"),
        ("builder_capability", m.buyer_problem),
        ("buyer_problem", Citation(source_id="invented", sentence=1)),
        ("buyer_problem", Citation(source_id=m.buyer_problem.source_id, sentence=0)),
        ("buyer_phrase", "made up"),
    ):
        assert validate(m.model_copy(update={field: value}), hits) is None
    a, b = asyncio.run(agent.discover("Next?"))["opportunities"]
    assert a["due_at"] == "2026-12-17T17:00:00-08:00" and not b["due_at"]
    assert "Imani" not in a["draft"]
    assert not any(word in b["draft"] for word in ("Maya", "Cedar", "PDF"))


@pytest.mark.parametrize(
    "replacement",
    [
        "I promised Maya Friday",
        "I promised Maya Chen a relevant demo by December 17, 2026 at 5 PM Pacific.",
    ],
)
def test_use_actual_promise_when_model_rewrites_it(agent, replacement):
    m = asyncio.run(agent.model()).opportunities[0]
    m.commitment = replacement
    card = validate(m, asyncio.run(agent.chunks("next")))
    assert (
        card["commitment"]
        == "I promised Maya a relevant demo by December 17, 2026 at 5 PM Pacific."
    )
    assert card["due_at"] == "2026-12-17T17:00:00-08:00"


def test_reversed_lead_is_rejected(agent):
    lead = asyncio.run(agent.model()).opportunities[1]
    lead.buyer_problem, lead.builder_capability = (
        lead.builder_capability,
        lead.buyer_problem,
    )
    lead.buyer_phrase, lead.builder_phrase = lead.builder_phrase, lead.buyer_phrase
    lead.commitment = ""
    assert validate(lead, asyncio.run(agent.chunks("follow up"))) is None


@pytest.fixture
def client(agent):
    origin = "http://127.0.0.1:8000"
    with TestClient(
        create_app(agent), base_url=origin, headers={"origin": origin}
    ) as c:
        yield c


def ask(client):
    return client.post(
        "/api/discover", json={"question": "Follow up?", "conversation": str(uuid4())}
    )


def test_actions_restart_and_correction(agent, client, tmp_path):
    assert client.get("/api/status").json()["count"] == 3
    assert client.get("/").status_code == 200
    cards = ask(client).json()["opportunities"]
    for card in cards:
        for _ in range(2):
            assert (
                client.post("/api/tasks", json={"handle": card["handle"]}).status_code
                == 200
            )
    again = ask(client).json()["opportunities"]
    assert (
        len(client.post("/api/tasks", json={"handle": again[0]["handle"]}).json()) == 2
    )
    body = dict(
        kind="correction",
        target="Imani Cole",
        text=(ROOT / "examples/correction.txt").read_text(),
    )
    result = client.post("/api/memories", json=body).json()
    assert [c["target"] for c in result["opportunities"]] == ["Maya Chen"]
    assert (
        client.post("/api/tasks", json={"handle": again[1]["handle"]}).status_code
        == 409
    )
    assert (
        client.patch("/api/tasks/" + cards[1]["id"], json={"state": "done"}).status_code
        == 409
    )
    assert (
        client.patch("/api/tasks/" + cards[0]["id"], json={"state": "done"}).status_code
        == 200
    )
    second = Agent(Store(tmp_path), agent.memory, agent.model)
    assert [t["state"] for t in second.store.tasks()] == ["paused", "done"]
    assert not asyncio.run(second.discover("follow up"))["opportunities"]
    assert not second.handles
    client.post(
        "/api/memories",
        json=dict(kind="restore", target="Imani Cole", text="Interested again."),
    )
    assert [t["state"] for t in second.store.tasks()] == ["open", "done"]


def test_failed_correction(agent, client):
    async def fail(text):
        raise RuntimeError("private diagnostic")

    agent.memory.write = fail
    resp = client.post(
        "/api/memories", json=dict(kind="correction", target="Imani Cole", text="Pause")
    )
    assert resp.status_code == 503 and "private diagnostic" not in resp.text
    assert client.get("/api/status").json()["pending"] == 1
    assert agent.store.blocked("Imani")
    assert not agent.store.blocked("Maya")


def test_recall_failure_and_empty(agent, client):
    docs = agent.memory.docs
    agent.memory.docs = []
    assert not ask(client).json()["opportunities"]

    async def fail(*args, **kwargs):
        raise TimeoutError

    agent.memory.search = fail
    assert ask(client).status_code == 504
    agent.memory = Recall()
    agent.memory.docs = docs
    assert len(ask(client).json()["opportunities"]) == 2


def test_http_boundaries(client):
    assert client.post("/api/tasks", json={"action": "spoof"}).status_code == 422
    assert (
        client.post(
            "/api/tasks", json={}, headers={"origin": "https://example.org"}
        ).status_code
        == 403
    )
    assert client.post("/api/tasks", content="{}").status_code == 415
    assert (
        client.post(
            "/api/memories", json=dict(kind="note", text="x" * 4001)
        ).status_code
        == 422
    )
    assert client.get("/.env").status_code == 404
    assert client.get("/api/status", headers={"host": "example.org"}).status_code == 400


def test_profile_update_invalidates_old_actions(agent, client, tmp_path):
    handle = ask(client).json()["opportunities"][0]["handle"]
    assert (
        client.put("/api/profile", json={"background": "SF", "goal": " "}).status_code
        == 422
    )
    profile = {"background": "New to SF", "goal": "Find a pilot"}
    assert client.put("/api/profile", json=profile).json() == profile
    assert (
        client.get("/api/status").json()["profile"]
        == Store(tmp_path).profile()
        == profile
    )
    assert client.post("/api/tasks", json={"handle": handle}).status_code == 409


def test_build_memory_is_separate_and_verified(agent, client, monkeypatch):
    from nia.memory import DATASET

    docs = []

    async def save(source, *, dataset):
        assert dataset == DATASET + "_build"
        docs.append(source)

    async def recall(question, *, dataset):
        assert dataset == DATASET + "_build"
        assert "buyer and builder" in question
        return docs

    monkeypatch.setattr(agent.memory, "write", save)
    monkeypatch.setattr(agent.memory, "search", recall)
    assert client.get("/api/decision").json() is None
    asyncio.run(agent.decision(index=True))
    result = client.get("/api/decision").json()
    assert result["checkpoint"] == "01M9XWARV583YJ8DFZSV5JT3RE"
    assert "validator rejected" in result["answer"]
    docs[0] = result["checkpoint"]
    assert client.get("/api/decision").json() is None
