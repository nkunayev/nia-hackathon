import re
from .store import passage


def norm(text):
    return " ".join(text.split())


class Agent:
    def __init__(self, store, memory):
        self.store = store
        self.memory = memory

    async def chunks(self, query):
        hits = {}
        for text in await self.memory.search(query):
            match = re.search(r"NIA-([a-f0-9]{16})", text)
            if match:
                key = match[1]
                n = self.store.note(key)
                if n and norm(passage(n)) in norm(text):
                    hits[key] = dict(n)
        return hits

    async def save(self, kind, title, body, target=""):
        n = self.store.register(kind, title, body, target)
        key = n["id"]
        if n["ready"]:
            return {"id": key, "state": "duplicate"}
        await self.memory.write(passage(n))
        if key not in await self.chunks(body):
            raise RuntimeError("Index pending")
        self.store.ready(key)
        return {"id": key, "state": "saved"}

    async def discover(self, question):
        query = (
            question
            + " Needs, capabilities, pilot requests, promises and sharing restrictions."
        )
        graph = await self.memory.search(query, graph=True)
        hits = await self.chunks(query)
        return dict(
            graph_entries=len(graph),
            graph_verified=sum(
                any(norm(passage(n)) in norm(t) for t in graph) for n in hits.values()
            ),
            sources=list(hits),
            facts=[n["body"] for n in hits.values()],
            writes=0,
        )
