import sqlite3
from datetime import datetime, timezone
from hashlib import sha256
from .memory import SPACE, HOME


def digest(*parts):
    return sha256("\0".join((SPACE, *parts)).encode()).hexdigest()[:16]


class Store:
    def __init__(self, home=HOME):
        home.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(home / "nia.sqlite", check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.execute("""CREATE TABLE IF NOT EXISTS notes(
            id TEXT PRIMARY KEY, kind TEXT, title TEXT, body TEXT, target TEXT,
            captured TEXT, ready INTEGER DEFAULT 0)""")

    def register(self, kind, title, body, target=""):
        body = body.replace("\r\n", "\n").replace("\r", "\n").strip()
        if not body or len(body) > 4000 or "\0" in body:
            raise ValueError("Expected 1–4000 characters")
        key = digest(kind, body, target)
        with self.db:
            self.db.execute(
                "INSERT OR IGNORE INTO notes VALUES(?,?,?,?,?,?,0)",
                (
                    key,
                    kind,
                    title,
                    body,
                    target,
                    datetime.now(timezone.utc).isoformat(),
                ),
            )
        return self.note(key)

    def blocks(self):
        return [
            r[0]
            for r in self.db.execute("SELECT target FROM notes WHERE kind='correction'")
        ]

    def blocked(self, name):
        return any(
            name.casefold().split()[0] == t.casefold().split()[0] for t in self.blocks()
        )

    def note(self, key):
        return self.db.execute("SELECT * FROM notes WHERE id=?", (key,)).fetchone()

    def ready(self, key):
        with self.db:
            self.db.execute("UPDATE notes SET ready=1 WHERE id=?", (key,))


def passage(n):
    return f"NIA-{n['id']} {n['kind']} {n['captured']} {n['target']}\n{n['body']}"
