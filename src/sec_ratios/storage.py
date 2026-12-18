from __future__ import annotations

import json
import sqlite3
import time
from pathlib import Path
from typing import Any


class CacheStore:
    """Simple SQLite key-value cache with TTL for SEC EDGAR responses."""

    def __init__(
        self,
        db_path: str | Path = ".sec_ratios_cache.db",
        ttl_seconds: int = 86400,
    ) -> None:
        self.db_path = Path(db_path)
        self.ttl_seconds = ttl_seconds
        self._init_db()

    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS cache (
                    key TEXT PRIMARY KEY,
                    payload TEXT NOT NULL,
                    fetched_at REAL NOT NULL
                )
                """
            )

    def get(self, key: str) -> dict[str, Any] | None:
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT payload, fetched_at FROM cache WHERE key = ?",
                (key,),
            ).fetchone()

        if row is None:
            return None

        payload_str, fetched_at = row
        if time.time() - fetched_at > self.ttl_seconds:
            return None

        return json.loads(payload_str)

    def set(self, key: str, payload: dict[str, Any]) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO cache (key, payload, fetched_at)
                VALUES (?, ?, ?)
                """,
                (key, json.dumps(payload), time.time()),
            )

    def clear(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("DELETE FROM cache")
