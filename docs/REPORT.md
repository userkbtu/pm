# Trading Agents Demo — Full Report

## Cover Page
- **Project:** Three-Agent Trading Orchestrator (FastAPI + Streamlit)
- **Author:** Your Name
- **Date:** 2025-12-16

## Abstract
A three-agent trading system is implemented with FastAPI and Streamlit. A Market Monitor ingests prices (Yahoo Finance with simulation fallback), a Decision Maker blends an ML classifier trained on a Kaggle Yahoo Finance dataset with a band rule, and an Execution Agent records trades to SQLite. The project exposes APIs, dashboards, logs, and persistence to demonstrate coordination and transparency.

## Introduction & Problem
Automated trading requires timely data ingestion, robust signal generation, and reliable execution. This project decomposes those needs into distinct agents that communicate to complete a trade cycle while remaining observable and resilient to data issues.

## Background / Related Work
- Event-driven trading architectures often separate market data adapters, signal engines, and order routers.
- Yahoo Finance (`yfinance`) is common for prototypes; production would use authenticated feeds/brokers.
- Logistic regression on historical returns is a baseline classifier; rule-based bands provide explainable fallbacks.

## System Design & Diagrams
- **Agents:** Market Monitor → Decision Maker → Execution Agent.
- **State:** `app/state.py` stores recent prices, decisions, trades, and logs for in-process communication.
- **Persistence:** SQLite (`db/sqlite.py`, `repositories/trade_repository.py`) in `data/trading.db` for trades; logs in memory.
- **ML Pipeline:** `services/decision_service.py`, `ml/model_manager.py` download the Kaggle Yahoo Finance dataset (2018–2023) via `kagglehub`, train a logistic regression on lagged returns, and cache models under `data/models/`.
- **APIs:** FastAPI (`app/main.py`) exposes health, status, logs, trades, and `/trade/run`; `/docs` provides Swagger UI.
- **UIs:** Static dashboard (`static/index.html`) and Streamlit dashboard (`streamlit_app.py`).
- **Runner:** `run.py` launches both FastAPI (8000) and Streamlit (8501) together.

## Build Process
1. Define shared Pydantic models and in-memory state.
2. Implement agents in isolated modules (monitor, decision, execution).
3. Add SQLite persistence layer and repository abstraction.
4. Wire FastAPI endpoints for orchestration, status, logs, and trades.
5. Create dashboards (static + Streamlit) to visualize communication.
6. Integrate ML training using Kaggle dataset; cache models on disk.
7. Add convenience runner and documentation.

## Results / What Happened
- End-to-end trade cycles run via API/UI; trades persist to SQLite with confirmation IDs.
- ML classifier trains on first invocation, then cached; rule-based fallback keeps decisions flowing.
- Dashboards show live status, logs, decisions, and trades.
- Bootstrap logic ensures at least one trade is recorded even if the initial decision is HOLD.

## What Worked / What Didn’t
- **Worked:** Modular agent separation, resilient data fetching (fallback simulation), SQLite durability, dual UIs, cached ML training.
- **Didn’t:** No real brokerage execution; ML signal is simple and not backtested; first-run ML download introduces startup latency.

## Conclusion & Future Ideas
The system demonstrates agent collaboration, observability, and persistence. Future improvements: integrate a broker API, add risk controls (position limits, stop-loss), enhance strategies/backtesting, schedule retraining, and enrich dashboards with charts and latency metrics.

## References
- FastAPI — https://fastapi.tiangolo.com/
- Streamlit — https://streamlit.io/
- yfinance — https://github.com/ranaroussi/yfinance
- kagglehub — https://github.com/Kaggle/kagglehub
- Uvicorn — https://www.uvicorn.org/

## Extra Materials
- Dashboards: `static/index.html`, `streamlit_app.py`
- Source code: `agents/*.py`, `app/*.py`, `services/*.py`, `ml/*.py`, `repositories/*.py`, `db/*.py`
- Stored trades: `data/trading.db`
