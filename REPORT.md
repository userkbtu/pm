# Trading Agents Demo — Report

## Cover Page
- **Project:** Three-Agent Trading Orchestrator (FastAPI)
- **Author:** Your Name
- **Date:** 2025-12-16

## Abstract
A FastAPI application demonstrates three cooperating agents: a Market Monitor fetches prices from Yahoo Finance (with simulation fallback), a Decision Maker selects BUY/SELL/HOLD via a rolling-average rule, and an Execution Agent records trades. The system exposes APIs, logs, and a small dashboard to visualize the workflow.

## Introduction & Problem
Automating trade decisions requires timely data ingestion, clear decision logic, and reliable execution. This project frames the challenge as a multi-agent interaction where each role is isolated but coordinated to complete a trade cycle.

## Background / Related Work
- Event-driven trading bots commonly separate data ingestion, signal generation, and order routing.
- Yahoo Finance is a popular public data source for prototyping; production systems would use authenticated feeds and brokers.
- Rule-based signals (e.g., moving averages with bands) are a baseline before adding ML or backtesting.

## System Design & Diagrams
- **Agents:** Market Monitor → Decision Maker → Execution Agent.
- **State:** Shared `app/state.py` holds price history, decisions, trades, and logs.
- **Flow:** HTTP call to `/trade/run` triggers monitor (data) → decision (instruction) → execution (confirmation) with logs at every hop.
- **Persistence:** Trades saved to SQLite (`db/sqlite.py`, `repositories/trade_repository.py`) under `data/trading.db`; logs kept in memory.
- **ML:** Decision logic wraps an ML layer (`services/decision_service.py`, `ml/model_manager.py`) that trains a logistic regression on the Kaggle Yahoo Finance dataset (2018–2023) via `kagglehub`, cached in `data/models/`.
- **UI:** `/` renders a dashboard that calls the API to show communication artifacts.

## Build Process
1. Define shared models (`app/models.py`) and state store (`app/state.py`).
2. Implement each agent in its own module (`agents/market_monitor.py`, `agents/decision_maker.py`, `agents/execution_agent.py`).
3. Wire orchestration and API endpoints (`app/main.py`).
4. Add dashboard (`static/index.html`) and documentation (`README.md`, this report).

## Results / What Happened
- Successful end-to-end cycles using live Yahoo Finance data when available.
- Simulation fallback keeps the pipeline runnable offline or during API hiccups.
- Trades recorded with confirmation ids; logs show agent messages for each cycle.

## What Worked / What Didn’t
- **Worked:** Modular agents, resilient data fetch, clear logging, simple UI for transparency.
- **Didn’t:** No real brokerage execution; strategy is intentionally simple and not backtested.

## Conclusion & Future Ideas
- The design cleanly separates concerns and demonstrates communication. Future work: plug into a broker API, add risk rules (stop-loss, exposure caps), expand strategies, and add backtesting.

## References
- FastAPI documentation — https://fastapi.tiangolo.com/
- Yahoo Finance API via `yfinance` — https://github.com/ranaroussi/yfinance
- Uvicorn ASGI server — https://www.uvicorn.org/

## Extra Materials
- Dashboard: `static/index.html`
- Source code: `app/*.py`, `agents/*.py`
- Sample trades: `data/trading.db` (SQLite)
