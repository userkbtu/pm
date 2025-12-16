from pathlib import Path
from typing import Any, Dict, Optional

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from agents.decision_maker import DecisionMaker
from agents.execution_agent import ExecutionAgent
from agents.market_monitor import MarketMonitor
from app.models import Decision, PriceTick, Trade
from app.state import state
from repositories.trade_repository import TradeRepository


class TradeRequest(BaseModel):
    symbol: str = "AAPL"
    quantity: Optional[int] = None


app = FastAPI(title="Trading Agents Demo", version="1.0.0")
monitor = MarketMonitor(state)
decision_maker = DecisionMaker(state)
trade_repo = TradeRepository()
execution_agent = ExecutionAgent(state, trade_repo)


def last_item(items: list[Any]) -> Any | None:
    return items[-1] if items else None


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.get("/status")
def status() -> Dict[str, Any]:
    latest_trade = trade_repo.last_trade()
    return {
        "price": last_item(state.price_history),
        "decision": last_item(state.decisions),
        "trade": latest_trade or last_item(state.trades),
        "log_count": len(state.logs),
        "trade_count": trade_repo.count_trades(),
    }


@app.get("/logs")
def get_logs() -> Dict[str, Any]:
    return {"logs": state.logs[-100:]}


@app.get("/trades")
def get_trades() -> Dict[str, Any]:
    return {"trades": trade_repo.recent_trades()}


@app.post("/trade/run")
def run_trade(request: TradeRequest) -> Dict[str, Any]:
    try:
        tick: PriceTick = monitor.fetch_price(request.symbol)
        decision: Decision = decision_maker.decide(tick)
        trade: Optional[Trade] = execution_agent.execute(decision, request.quantity)
    except Exception as exc:  # pragma: no cover - defensive for runtime usage
        state.log(f"Error in orchestration: {exc!r}")
        raise HTTPException(status_code=500, detail=str(exc))
    return {"tick": tick, "decision": decision, "trade": trade}


@app.get("/", response_class=HTMLResponse)
def ui() -> HTMLResponse:
    html_path = Path("static/index.html")
    if not html_path.exists():
        raise HTTPException(status_code=404, detail="UI not found")
    return HTMLResponse(html_path.read_text(encoding="utf-8"))
