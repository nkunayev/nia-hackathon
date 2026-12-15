import asyncio
import json
import os
import sys
import platform
from importlib.metadata import version
from .memory import ROOT, SPACE, DATASET, Memory
from .store import Store
from .agent import Agent


async def main(cmd, *args):
    agent = Agent(Store(), Memory())
    if cmd == "doctor":
        return dict(
            python=platform.python_version(),
            cognee=version("cognee"),
            space=SPACE,
            dataset=DATASET,
            configured=True,
            storage=True,
            methods=[m for m in ("remember", "recall") if hasattr(agent.memory.sdk, m)],
        )
    if cmd == "load":
        return [
            await agent.save(kind, title, (ROOT / "data/nia" / file).read_text())
            for kind, title, file in [
                ("portfolio", "Portfolio", "profile.txt"),
                ("note", "Earlier conversation", "conversation.txt"),
            ]
        ]
    if cmd in ("add", "correct"):
        from pathlib import Path

        path = Path(args[0])
        if not path.is_file() or path.suffix != ".txt" or path.stat().st_size > 16000:
            raise ValueError("Expected a short text file")
        return await agent.add(cmd == "correct", path.stem, path.read_text())
    if cmd == "ask":
        return await agent.discover(args[0])
    raise ValueError("Unknown command")


if __name__ == "__main__":
    # Keep third-party provider logs and exception bodies off the terminal.
    out = os.fdopen(os.dup(1), "w")
    with open(os.devnull, "w") as sink:
        os.dup2(sink.fileno(), 1)
        os.dup2(sink.fileno(), 2)
    try:
        print(
            json.dumps(asyncio.run(main(*sys.argv[1:])), ensure_ascii=False, indent=2),
            file=out,
        )
    except Exception as exc:
        import traceback

        print(
            type(exc).__name__,
            [(f.name, f.lineno) for f in traceback.extract_tb(exc.__traceback__)[-6:]],
            file=out,
        )
        sys.exit(1)
