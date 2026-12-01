"""Bounded-retention append-only public events; SQLite transactions preserve restart replay."""
from dataclasses import asdict
import json
from pathlib import Path
import sqlite3


class EventStore:
    def __init__(self, path: str):
        if path != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(path, check_same_thread=False)
        self.connection.execute("PRAGMA journal_mode=WAL")
        self.connection.execute("CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY, received_ms INTEGER NOT NULL, payload TEXT NOT NULL)")
        self.connection.execute("CREATE INDEX IF NOT EXISTS event_time ON events(received_ms)")
        self.connection.commit()

    def append(self, event):
        with self.connection:
            self.connection.execute("INSERT INTO events(received_ms,payload) VALUES (?,?)", (event.received_time_ms, json.dumps({"schema_version": 1, **asdict(event)})))

    def replay(self, since_ms: int = 0, limit: int = 1000):
        if not 1 <= limit <= 10000:
            raise ValueError("replay limit out of range")
        rows = self.connection.execute("SELECT payload FROM events WHERE received_ms>=? ORDER BY id LIMIT ?", (since_ms, limit))
        return [json.loads(row[0]) for row in rows]

    def prune(self, cutoff_ms: int) -> int:
        with self.connection:
            return self.connection.execute("DELETE FROM events WHERE received_ms<?", (cutoff_ms,)).rowcount

    def close(self):
        self.connection.close()
