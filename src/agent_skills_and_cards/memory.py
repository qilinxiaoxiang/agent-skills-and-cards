from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path


class LocalMemory:
    def __init__(self, path: str | Path):
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(
            """
            CREATE VIRTUAL TABLE IF NOT EXISTS memory USING fts5(
              id UNINDEXED, title, body, source UNINDEXED, created_at UNINDEXED
            );
            """
        )
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    def __enter__(self) -> LocalMemory:
        return self

    def __exit__(self, *_args) -> None:
        self.close()

    def add(self, *, item_id: str, title: str, body: str, source: str) -> None:
        if not all(value.strip() for value in (item_id, title, body, source)):
            raise ValueError("memory id, title, body, and source are required")
        self.conn.execute("DELETE FROM memory WHERE id=?", (item_id,))
        self.conn.execute(
            "INSERT INTO memory VALUES (?,?,?,?,?)",
            (
                item_id,
                title,
                body,
                source,
                datetime.now(timezone.utc).isoformat(timespec="seconds"),
            ),
        )
        self.conn.commit()

    def search(self, query: str, limit: int = 5) -> list[dict]:
        if not query.strip():
            return []
        if limit < 1:
            raise ValueError("limit must be positive")
        rows = self.conn.execute(
            """SELECT id,title,body,source,created_at,bm25(memory) AS rank
               FROM memory WHERE memory MATCH ? ORDER BY rank LIMIT ?""",
            (query, limit),
        )
        return [dict(row) for row in rows]
