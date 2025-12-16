from __future__ import annotations

from dataclasses import dataclass, field
from typing import List

from app.models import PriceTick, Decision, Trade


@dataclass
class SystemState:
    price_history: List[PriceTick] = field(default_factory=list)
    decisions: List[Decision] = field(default_factory=list)
    trades: List[Trade] = field(default_factory=list)
    logs: List[str] = field(default_factory=list)

    def log(self, message: str) -> None:
        self.logs.append(message)
        if len(self.logs) > 200:
            self.logs.pop(0)


state = SystemState()
