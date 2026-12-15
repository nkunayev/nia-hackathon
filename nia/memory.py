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


def configure():
    for key, val in (
        ("LLM_PROVIDER", "gemini"),
        ("LLM_MODEL", "gemini/gemini-3.1-flash-lite"),
        ("EMBEDDING_PROVIDER", "fastembed"),
        ("EMBEDDING_DIMENSIONS", "384"),
        ("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"),
    ):
        if os.getenv(key) != val:
            raise ValueError(f"Check {key}")
    if not os.getenv("LLM_API_KEY"):
        raise ValueError("Missing LLM_API_KEY")
    os.environ.update(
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

    async def write(self, passage):
        await self.sdk.remember(
            passage, dataset_name=DATASET, self_improvement=False, chunk_size=8192
        )

    async def search(self, question, graph=False):
        types = self.sdk.SearchType
        from cognee.exceptions import CogneeValidationError

        try:
            results = await self.sdk.recall(
                question,
                datasets=[DATASET],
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
