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
        self.db.execute(
            """CREATE TABLE IF NOT EXISTS tasks(
            id TEXT PRIMARY KEY, target TEXT, action TEXT, due_at TEXT, state TEXT DEFAULT 'open')"""
        )
        self.db.execute("""CREATE TABLE IF NOT EXISTS participants(
            task TEXT, name TEXT, PRIMARY KEY(task,name))""")

        self.db.execute("""CREATE TABLE IF NOT EXISTS profile(
            id INTEGER PRIMARY KEY CHECK(id=1), background TEXT, goal TEXT)""")

    def profile(self):
        row = self.db.execute("SELECT background,goal FROM profile").fetchone()
        return dict(row) if row else None

    def set_profile(self, background, goal):
        with self.db:
            self.db.execute(
                "INSERT OR REPLACE INTO profile VALUES(1,?,?)", (background, goal)
            )

    def register(self, kind, title, body, target=""):
        body = body.replace("\r\n", "\n").replace("\r", "\n").strip()
        if not body or len(body) > 4000 or "\0" in body:
            raise ValueError("Expected 1–4000 characters")
        key = digest(kind, body, target)
        if target:
            last = self.db.execute(
                "SELECT id,kind,body FROM notes WHERE target=? COLLATE NOCASE ORDER BY rowid DESC LIMIT 1",
                (target,),
            ).fetchone()
            if last:
                key = (
                    last["id"]
                    if (last["kind"], last["body"]) == (kind, body)
                    else digest(key, last["id"])
                )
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
            if target:
                self.sync_tasks()
        return self.note(key)

    def blocks(self):
        return [dict(r) for r in self.db.execute("""
            SELECT target,body,ready,captured FROM notes WHERE rowid IN
            (SELECT max(rowid) FROM notes WHERE target!='' GROUP BY lower(target))
            AND (kind='correction' OR ready=0)""")]

    def blocked(self, name):
        parts = name.casefold().split()
        for block in self.blocks():
            other = block["target"].casefold().split()
            if parts == other or (
                min(len(parts), len(other)) == 1 and parts[0] == other[0]
            ):
                return True
        return False

    def sync_tasks(self):
        for row in self.tasks():
            if row["state"] != "done":
                others = self.db.execute(
                    "SELECT name FROM participants WHERE task=?", (row["id"],)
                )
                restricted = self.blocked(row["target"]) or any(
                    self.blocked(r[0]) for r in others
                )
                state = "paused" if restricted else "open"
                self.db.execute(
                    "UPDATE tasks SET state=? WHERE id=?", (state, row["id"])
                )

    def tasks(self):
        return [
            dict(r) for r in self.db.execute("SELECT * FROM tasks ORDER BY rowid DESC")
        ]

    def create(self, card):
        with self.db:
            if self.blocked(card["target"]) or any(
                self.blocked(name) for name in card.get("participants", [])
            ):
                raise LookupError
            self.db.execute(
                "INSERT OR IGNORE INTO tasks(id,target,action,due_at) VALUES(:id,:target,:action,:due_at)",
                card,
            )
            self.db.executemany(
                "INSERT OR IGNORE INTO participants VALUES(?,?)",
                [(card["id"], name) for name in card.get("participants", [])],
            )
        return self.tasks()

    def complete(self, key):
        with self.db:
            if not self.db.execute(
                "UPDATE tasks SET state='done' WHERE id=? AND state='open'", (key,)
            ).rowcount:
                raise LookupError
        return self.tasks()

    def note(self, key):
        return self.db.execute("SELECT * FROM notes WHERE id=?", (key,)).fetchone()

    def ready(self, key):
        with self.db:
            self.db.execute("UPDATE notes SET ready=1 WHERE id=?", (key,))
            self.sync_tasks()


def passage(n):
    return f"NIA-{n['id']} {n['kind']} {n['captured']} {n['target']}\n{n['body']}"
