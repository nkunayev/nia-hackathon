import asyncio
import httpx
import pytest
from nia import memory, models
from nia.agent import Agent
from nia.store import Store


def test_missing_key(monkeypatch):
    for line in (memory.ROOT / ".env.example").read_text().splitlines():
        key, value = line.split("=", 1)
        monkeypatch.setenv(key, value)
    with pytest.raises(ValueError, match="Missing LLM_API_KEY"):
        memory.configure()


def test_malformed_generation(monkeypatch):
    calls = []

    async def respond(client, url, **kwargs):
        assert (
            url.startswith("https://generativelanguage.googleapis.com/")
            and "?" not in url
        )
        calls.append(1)
        return httpx.Response(
            200, request=httpx.Request("POST", url), json={"candidates": []}
        )

    monkeypatch.setenv("LLM_MODEL", "gemini/test")
    monkeypatch.setenv("LLM_API_KEY", "fictional")
    monkeypatch.setattr(httpx.AsyncClient, "post", respond)
    with pytest.raises(RuntimeError, match="Invalid model"):
        asyncio.run(models.propose("question", [], {}))
    assert len(calls) == 2


def test_pending_index_and_isolation(tmp_path):
    class Delayed:
        async def write(self, text):
            self.text = text

        async def search(self, q, graph=False):
            return [self.text] if self.visible else []

    mem = Delayed()
    mem.visible = False
    agent = Agent(Store(tmp_path / "one"), mem)
    other = Agent(Store(tmp_path / "two"), mem)

    def save():
        return asyncio.run(agent.save("note", "Test", "This is a fictional note."))

    with pytest.raises(RuntimeError, match="Index pending"):
        save()
    assert not agent.store.note(mem.text[4:20])["ready"]
    mem.visible = True
    assert save()["state"] == "saved"
    assert save()["state"] == "duplicate"
    assert not asyncio.run(other.chunks("query"))
    assert not other.store.tasks()


def test_claude_primary_and_gemini_fallback(monkeypatch):
    import anthropic
    from nia.network import Answer

    for key in (
        "LLM_PROVIDER",
        "LLM_API_KEY",
        "LLM_MODEL",
        "GEMINI_API_KEY",
        "NIA_FALLBACK_KEY",
    ):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("NIA_PROVIDER", "auto")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "fictional-claude")
    monkeypatch.setenv("LLM_API_KEY", "fictional-gemini")
    memory.configure_provider()
    assert memory.os.environ["LLM_MODEL"] == "anthropic/claude-haiku-5-5"
    assert memory.os.environ["LLM_API_KEY"] == "fictional-claude"

    async def unavailable(self, **kwargs):
        assert kwargs["model"] == "claude-haiku-5-5"
        raise anthropic.APIConnectionError(
            request=httpx.Request("POST", "https://api.anthropic.com")
        )

    async def respond(client, url, **kwargs):
        assert "googleapis.com" in url
        assert kwargs["headers"]["x-goog-api-key"] == "fictional-gemini"
        return httpx.Response(
            200,
            request=httpx.Request("POST", url),
            json={"candidates": [{"content": {"parts": [{"text": '{"facts":[1]}'}]}}]},
        )

    monkeypatch.setattr(
        anthropic.resources.messages.AsyncMessages, "parse", unavailable
    )
    monkeypatch.setattr(httpx.AsyncClient, "post", respond)
    assert asyncio.run(models.generate("test", {}, Answer)).facts == [1]
    monkeypatch.setenv("NIA_PROVIDER", "anthropic")
    memory.configure_provider()
    with pytest.raises(anthropic.APIConnectionError):
        asyncio.run(models.generate("test", {}, Answer))
    monkeypatch.setenv("NIA_PROVIDER", "gemini")
    memory.configure_provider()
    assert memory.os.environ["LLM_API_KEY"] == "fictional-gemini"
