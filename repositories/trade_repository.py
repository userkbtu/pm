from __future__ import annotations

from typing import List, Optional

from app.models import Trade
from db.sqlite import get_connection, init_db, rows_to_dicts


class TradeRepository:
    def __init__(self) -> None:
        init_db()

    def save_trade(self, trade: Trade) -> None:
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO trades (symbol, action, price, quantity, decided_at, executed_at, confirmation_id, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    trade.symbol,
                    trade.action.value,
                    trade.price,
                    trade.quantity,
                    trade.decided_at.isoformat(),
                    trade.executed_at.isoformat(),
                    trade.confirmation_id,
                    trade.status,
                ),
            )
            conn.commit()

    def recent_trades(self, limit: int = 50) -> List[dict]:
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM trades ORDER BY executed_at DESC LIMIT ?", (limit,)
            ).fetchall()
        return rows_to_dicts(rows)

    def last_trade(self) -> Optional[dict]:
        trades = self.recent_trades(limit=1)
        return trades[0] if trades else None

    def count_trades(self) -> int:
        with get_connection() as conn:
            row = conn.execute("SELECT COUNT(*) as c FROM trades").fetchone()
        return int(row["c"]) if row else 0
