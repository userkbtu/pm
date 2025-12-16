from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class Action(str, Enum):
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"


class PriceTick(BaseModel):
    symbol: str = Field(..., description="Ticker symbol, e.g. AAPL")
    price: float = Field(..., description="Latest observed price")
    observed_at: datetime = Field(default_factory=datetime.utcnow)
    source: str = Field(default="yfinance", description="Data provider or fallback source")


class Decision(BaseModel):
    action: Action
    reason: str
    price: float
    symbol: str
    decided_at: datetime = Field(default_factory=datetime.utcnow)


class Trade(BaseModel):
    symbol: str
    action: Action
    price: float
    quantity: int
    decided_at: datetime
    executed_at: datetime = Field(default_factory=datetime.utcnow)
    status: str = "submitted"
    confirmation_id: Optional[str] = None

