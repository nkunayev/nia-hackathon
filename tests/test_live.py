import json
import os
import subprocess
import sys
import uuid

import pytest

pytestmark = pytest.mark.live


@pytest.fixture
def run():
    env = dict(os.environ, NIA_SPACE="test_" + uuid.uuid4().hex[:12])

    def command(*args):
        result = subprocess.run(
            [sys.executable, "-m", "nia", *args],
            env=env,
            capture_output=True,
            timeout=240,
            text=True,
        )
        assert result.returncode == 0, result.stdout
        return json.loads(result.stdout)

    return command


def test_independent_restart(tmp_path, run):
    note = tmp_path / "note.txt"
    note.write_text(
        "Ari at Dockside Books needs a way to spot repeated stock records. I promised Ari a demo. No date was agreed."
    )
    assert not run("add", str(note))["opportunities"]
    note.write_text(
        "I'm Dev. I made TwinCheck to find duplicate inventory entries. I also made an appointment calendar."
    )
    for result in (run("add", str(note)), run("ask", "What should I follow up on?")):
        (card,) = result["opportunities"]
        assert card["target"] == "Ari" and card["due_at"] is None
        assert "TwinCheck" in card["evidence"][1]["quote"]
        assert len(result["retrieval"]["sources"]) == 2
    assert not result["retrieval"]["writes"]


def test_full_story(run):
    question = "What should I follow up on?"
    assert [r["state"] for r in run("load")] == ["saved", "saved"]
    assert [r["state"] for r in run("load")] == ["duplicate", "duplicate"]
    before = run("ask", "What did I build, and what did I promise the other builder?")
    assert not before["opportunities"]
    assert len({q["source_id"] for q in before["facts"]}) == 2
    assert any("QuoteKit" in q["quote"] for q in before["facts"])
    assert any(
        "I promised Imani a private heads-up" in q["quote"] for q in before["facts"]
    )
    for r in (run("add", "examples/buyer.txt"), run("ask", question)):
        a, b = r["opportunities"]
        assert a["target"] == "Maya Chen" and a["due_at"] == "2026-12-17T17:00:00-08:00"
        assert b["target"] == "Imani Cole" and b["due_at"] is None
        assert "QuoteKit" in a["evidence"][1]["quote"]
        assert "Maya" not in b["draft"] and "Cedar" not in b["draft"]
        assert len(r["retrieval"]["sources"]) == 3
    assert r["retrieval"]["writes"] == 0
    for r in (run("correct", "examples/correction.txt"), run("ask", question)):
        assert len(r["retrieval"]["sources"]) == 4
        assert [c["target"] for c in r["opportunities"]] == ["Maya Chen"]
    assert r["retrieval"]["writes"] == 0
