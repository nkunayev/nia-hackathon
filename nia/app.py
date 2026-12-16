import asyncio
from typing import Literal
from uuid import UUID

import anthropic
import httpx
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field

from .memory import ROOT, DATASET, SPACE
from .models import retry_seconds


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Note(Input):
    text: str = Field(min_length=1, max_length=4000)
    title: str = Field(default="", max_length=80)
    kind: Literal["note", "correction", "restore"]
    target: str = Field(default="", max_length=70)


class Profile(Input):
    background: str = Field(min_length=1, max_length=600)
    goal: str = Field(min_length=1, max_length=300)


class Question(Input):
    question: str = Field(min_length=1, max_length=600)
    conversation: UUID


class Action(Input):
    handle: str = Field(pattern="^[a-f0-9]{32}$")


class Done(Input):
    state: Literal["done"]


def create_app(agent, port=8000):
    app = FastAPI(openapi_url=None)
    lock = asyncio.Lock()
    store = agent.store

    @app.middleware("http")
    async def local(request: Request, call_next):
        host = request.headers.get("host")
        if host not in (f"127.0.0.1:{port}", f"localhost:{port}"):
            return JSONResponse({}, 400)
        if request.method != "GET":
            if request.headers.get("origin") != f"http://{host}":
                return JSONResponse({}, 403)
            if (
                request.headers.get("content-type", "").split(";")[0]
                != "application/json"
            ):
                return JSONResponse({}, 415)
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'"
        )
        return response

    @app.get("/api/status")
    async def status():
        count, pending = store.db.execute(
            "SELECT count(*) FILTER(WHERE ready),count(*) FILTER(WHERE NOT ready) FROM notes"
        ).fetchone()
        return dict(
            space=SPACE,
            dataset=DATASET,
            contacts=store.db.execute(
                "SELECT count(*) FROM notes WHERE kind='contact' AND ready"
            ).fetchone()[0],
            count=count,
            pending=pending,
            phase=agent.phase,
            restrictions=store.blocks(),
            profile=store.profile(),
        )

    @app.put("/api/profile")
    async def profile(update: Profile):
        async with lock:
            store.set_profile(update.background, update.goal)
            agent.handles.clear()
            return store.profile()

    async def run(fn, *args):
        async with lock:
            try:
                async with asyncio.timeout(175):
                    return await fn(*args)
            except (TimeoutError, httpx.TimeoutException, anthropic.APITimeoutError):
                code, message = 504, "Memory timed out. Please retry."
            except Exception as exc:
                code, message = (
                    503,
                    "Could not verify memory. Check the connection and retry.",
                )
                if (
                    isinstance(exc, (httpx.HTTPStatusError, anthropic.APIStatusError))
                    and exc.response.status_code == 429
                ):
                    code = 429
                    message = f"The AI provider reached its request limit. Retry in {retry_seconds(exc.response)} seconds."
                if isinstance(exc, ValueError) and str(exc) in (
                    "Specify a correction target",
                    "Invalid target",
                ):
                    code, message = 422, "Enter the person's name in the correction."
            agent.handles.clear()
            agent.phase = "error"
            raise HTTPException(code, message)

    @app.get("/api/decision")
    async def decision():
        async with lock:
            try:
                async with asyncio.timeout(15):
                    return await agent.decision()
            except Exception:
                raise HTTPException(503, "Could not read development memory.")

    @app.get("/api/people")
    async def directory():
        return await run(agent.directory)

    @app.post("/api/memories")
    async def save(note: Note):
        if note.kind == "restore" and not note.target:
            raise HTTPException(422, "Name the person to restore.")
        return await run(
            agent.add,
            note.kind != "note",
            note.title or note.kind.capitalize(),
            note.text,
            note.target,
            note.kind == "restore",
        )

    @app.post("/api/discover")
    async def discover(q: Question):
        return await run(agent.discover, q.question)

    @app.get("/api/tasks")
    async def tasks():
        return store.tasks()

    @app.post("/api/tasks")
    async def task(a: Action):
        async with lock:
            try:
                return agent.create(a.handle)
            except LookupError:
                raise HTTPException(
                    409, "This suggestion expired. Discover opportunities again."
                )

    @app.patch("/api/tasks/{key}")
    async def complete(key: str, change: Done):
        async with lock:
            try:
                result = store.complete(key)
                agent.handles = {
                    h: c for h, c in agent.handles.items() if c["id"] != key
                }
                return result
            except LookupError:
                raise HTTPException(409, "This task is no longer open.")

    app.mount("/", StaticFiles(directory=ROOT / "nia/static", html=True))
    return app
