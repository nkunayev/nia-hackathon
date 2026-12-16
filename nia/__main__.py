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
    if cmd == "serve":
        import uvicorn
        from .app import create_app

        port = int(os.getenv("NIA_PORT", "8000"))
        if not 1024 <= port <= 65535:
            raise ValueError("Expected a port between 1024 and 65535")
        server = uvicorn.Server(
            uvicorn.Config(
                create_app(agent, port), host="127.0.0.1", port=port, access_log=False
            )
        )
        print(f"NIA · {DATASET} · http://127.0.0.1:{port}", file=out, flush=True)
        await server.serve()
        return
    if cmd == "doctor":
        return dict(
            python=platform.python_version(),
            cognee=version("cognee"),
            space=SPACE,
            dataset=DATASET,
            configured=True,
            model=os.environ["LLM_MODEL"],
            recommendation_fallback="gemini" if os.getenv("NIA_FALLBACK_KEY") else None,
            storage=True,
            methods=[m for m in ("remember", "recall") if hasattr(agent.memory.sdk, m)],
        )
    if cmd == "decision":
        result = await agent.decision(index=True)
        if not result:
            raise RuntimeError("Checkpoint indexing pending")
        return result
    if cmd == "network":
        from .network import load_network

        if not agent.store.profile():
            agent.store.set_profile(
                "I'm Casey, a builder new to San Francisco. I built QuoteKit for supplier comparisons and BadgeBee for event check-in.",
                "Find my first pilot for QuoteKit or BadgeBee. Prioritize potential customers and local collaborators.",
            )
        return await load_network(agent, lambda line: print(line, file=out, flush=True))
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


async def run():
    args = sys.argv[1:]
    counts = {
        "doctor": 1,
        "serve": 1,
        "load": 1,
        "network": 1,
        "decision": 1,
        "ask": 2,
        "add": 2,
        "correct": 2,
    }
    if not args or len(args) != counts.get(args[0]):
        print(
            'Usage: python -m nia {doctor|load|network|decision|serve|ask "question"|add note.txt|correct correction.txt}',
            file=out,
        )
        sys.exit(2)
    async with asyncio.timeout({"serve": None, "network": 1800}.get(args[0], 240)):
        return await main(*args)


if __name__ == "__main__":
    # Keep third-party provider logs and exception bodies off the terminal.
    out = os.fdopen(os.dup(1), "w")
    with open(os.devnull, "w") as sink:
        os.dup2(sink.fileno(), 1)
        os.dup2(sink.fileno(), 2)
    try:
        result = asyncio.run(run())
        if isinstance(result, dict):
            result.pop("directory", None)
        print(json.dumps(result, ensure_ascii=False, indent=2), file=out)
    except Exception as exc:
        message = "Check provider access and retry. Pending corrections block actions locally."
        if isinstance(exc, ValueError) and str(exc).startswith(
            (
                "Check LLM_",
                "Check EMBEDDING_",
                "Missing LLM_",
                "Missing ANTHROPIC_",
                "Check NIA_PROVIDER",
                "Specify a correction",
                "Expected ",
            )
        ):
            message = str(exc)
        print(type(exc).__name__, message, file=out)
        sys.exit(1)
