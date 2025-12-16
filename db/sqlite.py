from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable, List

DB_PATH = Path("data/trading.db")


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS trades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                action TEXT NOT NULL,
                price REAL NOT NULL,
                quantity INTEGER NOT NULL,
                decided_at TEXT NOT NULL,
                executed_at TEXT NOT NULL,
                confirmation_id TEXT NOT NULL UNIQUE,
                status TEXT NOT NULL
            )
            """
        )
        conn.commit()


def rows_to_dicts(rows: Iterable[sqlite3.Row]) -> List[dict]:
    return [dict(row) for row in rows]

