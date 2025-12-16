# Trading Agents Demo — Documentation

## Overview
Three cooperating agents form a trading pipeline: a Market Monitor ingests prices, a Decision Maker blends an ML signal with a rule-based band to choose BUY/SELL/HOLD, and an Execution Agent records trades to SQLite. FastAPI exposes orchestration endpoints; Streamlit provides an interactive dashboard.

## Architecture
- **Agents:** `agents/market_monitor.py`, `agents/decision_maker.py`, `agents/execution_agent.py`
- **State:** `app/state.py` holds in-memory price history, decisions, trades (recent), and logs.
- **ML:** `services/decision_service.py`, `ml/model_manager.py` train/cache a logistic regression on the Kaggle Yahoo Finance dataset (2018–2023) via `kagglehub`, stored under `data/models/`.
- **Persistence:** SQLite at `data/trading.db` via `db/sqlite.py` and `repositories/trade_repository.py`.
- **API:** `app/main.py` (FastAPI) exposes health, status, logs, trades, and `/trade/run`.
- **UI:** `static/index.html` (vanilla JS) and `streamlit_app.py` (Streamlit dashboard).
- **Orchestration helper:** `run.py` starts FastAPI and Streamlit together.

## Data Flow
1. Client calls `/trade/run` (or presses a button in the UI/Streamlit).
2. **Market Monitor** fetches price via Yahoo Finance (`yfinance`) with simulated fallback.
3. **Decision Maker**: ML probability → thresholded BUY/SELL/HOLD; falls back to band rule; first-ever HOLD bootstraps to BUY to ensure persistence.
4. **Execution Agent** records trades in memory and SQLite, assigns confirmation id, and logs events.
5. Status/logs/trades endpoints and dashboards display the latest artifacts.

## API Endpoints
- `GET /health` — service ok
- `POST /trade/run` — `{ "symbol": "AAPL", "quantity": 10 }` → tick, decision, trade
- `GET /status` — latest price/decision/trade, counters
- `GET /logs` — recent logs
- `GET /trades` — recent trades from SQLite
- `GET /docs` — FastAPI Swagger UI
- `GET /` — static dashboard

## Running the system
```bash
pip install -r requirements.txt
# Option A: start services together
python run.py
# Option B: start separately
uvicorn app.main:app --reload
streamlit run streamlit_app.py
```
- FastAPI listens on `http://127.0.0.1:8000`
- Streamlit dashboard on `http://127.0.0.1:8501` (uses API_BASE env/secret if overridden)

## Files & Folders
- `agents/` — three agent implementations
- `app/` — FastAPI entry (`main.py`), models, state
- `services/` — decision service wrapper
- `ml/` — model manager for Kaggle-based training
- `repositories/`, `db/` — SQLite access
- `static/` — simple HTML dashboard
- `streamlit_app.py` — Streamlit UI
- `data/` — `trading.db` (SQLite), `models/` (cached ML)
- `docs/` — this documentation and report

## Notes
- First ML decision triggers dataset download; allow a few seconds on first run.
- If Yahoo Finance fails, prices are simulated to keep the pipeline alive.
- Logs are in-memory (last 200); trades persisted to SQLite for durability.
