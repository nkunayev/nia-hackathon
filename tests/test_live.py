import json
import os
import subprocess
import sys
import uuid

import pytest


@pytest.mark.live
def test_independent_restart(tmp_path):
    env = dict(os.environ, NIA_SPACE="test_" + uuid.uuid4().hex[:12])

    def run(*args):
        result = subprocess.run(
            [sys.executable, "-m", "nia", *args],
            env=env,
            capture_output=True,
            timeout=240,
            text=True,
        )
        assert result.returncode == 0, result.stdout
        return json.loads(result.stdout)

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
