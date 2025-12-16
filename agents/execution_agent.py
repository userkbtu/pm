import uuid

from app.models import Action, Decision, Trade
from app.state import SystemState
from repositories.trade_repository import TradeRepository


class ExecutionAgent:
    def __init__(self, state: SystemState, trade_repo: TradeRepository, default_quantity: int = 10):
        self.state = state
        self.trade_repo = trade_repo
        self.default_quantity = default_quantity

    def execute(self, decision: Decision, quantity: int | None = None) -> Trade | None:
        if decision.action == Action.HOLD:
            self.state.log("ExecutionAgent -> HOLD received, no trade placed")
            return None
        qty = quantity or self.default_quantity
        trade = Trade(
            symbol=decision.symbol,
            action=decision.action,
            price=decision.price,
            quantity=qty,
            decided_at=decision.decided_at,
            confirmation_id=str(uuid.uuid4()),
            status="filled",
        )
        self.state.trades.append(trade)
        if len(self.state.trades) > 500:
            self.state.trades.pop(0)
        self.trade_repo.save_trade(trade)
        self.state.log(
            f"ExecutionAgent -> executed {trade.action} {trade.symbol} x{trade.quantity} @ {trade.price}"
        )
        return trade
