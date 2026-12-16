import os
import re
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
SPACE = os.getenv("NIA_SPACE", "demo")
if not re.fullmatch("[a-z0-9_]{1,32}", SPACE):
    raise ValueError("Invalid NIA_SPACE")
DATASET = f"nia_{SPACE}_life"
HOME = ROOT / ".nia" / "spaces" / SPACE


CLAUDE = "claude-haiku-5-5"
GEMINI = "gemini-3.1-flash-lite"


def configure_provider():
    choice = os.getenv("NIA_PROVIDER", "auto")
    if choice not in ("auto", "anthropic", "gemini"):
        raise ValueError("Check NIA_PROVIDER")
    claude = os.getenv("ANTHROPIC_API_KEY", "").strip()
    gemini = os.getenv("GEMINI_API_KEY") or (
        os.getenv("LLM_API_KEY", "") if os.getenv("LLM_PROVIDER") != "anthropic" else ""
    )
    if choice == "auto":
        choice = "anthropic" if claude else "gemini"
    primary = claude if choice == "anthropic" else gemini
    if not primary:
        raise ValueError(
            "Missing ANTHROPIC_API_KEY"
            if choice == "anthropic"
            else "Missing LLM_API_KEY or GEMINI_API_KEY"
        )
    fallback = (
        gemini
        if choice == "anthropic" and os.getenv("NIA_PROVIDER", "auto") == "auto"
        else ""
    )
    os.environ.update(
        LLM_PROVIDER=choice,
        LLM_MODEL=choice + "/" + (CLAUDE if choice == "anthropic" else GEMINI),
        LLM_API_KEY=primary,
        GEMINI_API_KEY=gemini,
        NIA_FALLBACK_KEY=fallback,
    )


def configure():
    configure_provider()
    for key, val in (
        ("EMBEDDING_PROVIDER", "fastembed"),
        ("EMBEDDING_DIMENSIONS", "384"),
        ("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"),
    ):
        if os.getenv(key) != val:
            raise ValueError(f"Check {key}")
    os.environ.update(
        # Cognee otherwise reloads the legacy .env with override=True during import.
        PYTHON_DOTENV_DISABLED="1",
        SYSTEM_ROOT_DIRECTORY=str(HOME / "system"),
        DATA_ROOT_DIRECTORY=str(HOME / "data"),
        COGNEE_LOGS_DIR=str(HOME / "logs"),
        TELEMETRY_DISABLED="1",
        LOG_LEVEL="ERROR",
        LITELLM_LOCAL_MODEL_COST_MAP="True",
    )
    import cognee

    return cognee


class Memory:
    def __init__(self):
        self.sdk = configure()

    async def write(self, passage, *, dataset=DATASET):
        await self.sdk.remember(
            passage, dataset_name=dataset, self_improvement=False, chunk_size=8192
        )

    async def search(self, question, graph=False, *, dataset=DATASET):
        types = self.sdk.SearchType
        from cognee.exceptions import CogneeValidationError

        try:
            results = await self.sdk.recall(
                question,
                datasets=[dataset],
                scope="graph",
                auto_route=False,
                query_type=types.GRAPH_COMPLETION if graph else types.CHUNKS,
                only_context=graph,
                top_k=20 if graph else 150,
            )
        except CogneeValidationError:
            if not (HOME / "system").exists():
                return []
            raise
        return [r.text for r in results]
