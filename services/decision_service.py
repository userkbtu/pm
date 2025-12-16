from __future__ import annotations

from statistics import mean
from typing import List, Optional

from app.models import Action, Decision, PriceTick
from app.state import SystemState
from ml.model_manager import PriceDirectionModel


class DecisionService:
    def __init__(
        self,
        state: SystemState,
        window: int = 15,
        band: float = 0.0025,
        model_symbol: str = "AAPL",
    ):
        self.state = state
        self.window = window
        self.band = band
        self.model = PriceDirectionModel(model_symbol)

    def _rule_based(self, tick: PriceTick) -> Decision:
        recent: List[PriceTick] = self.state.price_history[-self.window :]
        reference = mean([item.price for item in recent]) if recent else tick.price
        delta = (tick.price - reference) / reference if reference else 0
        if delta <= -self.band:
            action = Action.BUY
            reason = f"Rule: Price {tick.price:.2f} is {abs(delta):.3%} below {reference:.2f}"
        elif delta >= self.band:
            action = Action.SELL
            reason = f"Rule: Price {tick.price:.2f} is {delta:.3%} above {reference:.2f}"
        else:
            action = Action.HOLD
            reason = f"Rule: Price {tick.price:.2f} near average {reference:.2f}"
        return Decision(action=action, reason=reason, price=tick.price, symbol=tick.symbol)

    def _ml_based(self, tick: PriceTick) -> Optional[Decision]:
        returns_window = [pt.price for pt in self.state.price_history[-6:]]
        if len(returns_window) < 6:
            return None
        returns = []
        for i in range(1, len(returns_window)):
            prev = returns_window[i - 1]
            curr = returns_window[i]
            if prev <= 0:
                return None
            returns.append((curr - prev) / prev)
        proba_up = self.model.predict_proba(returns)
        if proba_up is None:
            return None
        threshold_buy = 0.55
        threshold_sell = 0.45
        if proba_up >= threshold_buy:
            action = Action.BUY
            reason = f"ML: {proba_up:.2%} up probability"
        elif proba_up <= threshold_sell:
            action = Action.SELL
            reason = f"ML: {1 - proba_up:.2%} down probability"
        else:
            action = Action.HOLD
            reason = f"ML: Neutral ({proba_up:.2%} up)"
        return Decision(action=action, reason=reason, price=tick.price, symbol=tick.symbol)

    def decide(self, tick: PriceTick) -> Decision:
        ml_decision = None
        try:
            ml_decision = self._ml_based(tick)
        except Exception as exc:  # pragma: no cover - resilience
            self.state.log(f"DecisionService ML fallback: {exc!r}")
        decision = ml_decision or self._rule_based(tick)
        if decision.action == Action.HOLD and not self.state.trades:
            decision = Decision(
                action=Action.BUY,
                reason="Bootstrap: first cycle with HOLD, placing small BUY to persist a trade sample",
                price=tick.price,
                symbol=tick.symbol,
            )
        self.state.decisions.append(decision)
        if len(self.state.decisions) > 500:
            self.state.decisions.pop(0)
        self.state.log(f"DecisionMaker -> {decision.action} ({decision.reason})")
        return decision
