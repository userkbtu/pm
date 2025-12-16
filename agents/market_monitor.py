import random
from typing import Optional

import yfinance as yf

from app.models import PriceTick
from app.state import SystemState


class MarketMonitor:
    def __init__(self, state: SystemState):
        self.state = state

    def fetch_price(self, symbol: str) -> PriceTick:
        price: Optional[float] = None
        source = "yfinance"
        try:
            ticker = yf.Ticker(symbol)
            history = ticker.history(period="1d", interval="1m")
            if not history.empty:
                price = float(history["Close"].dropna().iloc[-1])
        except Exception as exc:  # pragma: no cover - defensive logging
            self.state.log(f"MarketMonitor error fetching {symbol}: {exc!r}")
            price = None
        if price is None:
            base = self.state.price_history[-1].price if self.state.price_history else 100.0
            price = round(base * (1 + random.uniform(-0.003, 0.003)), 2)
            source = "simulated"
        tick = PriceTick(symbol=symbol, price=price, source=source)
        self.state.price_history.append(tick)
        if len(self.state.price_history) > 500:
            self.state.price_history.pop(0)
        self.state.log(f"MarketMonitor -> {tick.symbol} @ {tick.price} ({tick.source})")
        return tick

