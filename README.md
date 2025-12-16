# Trading Agents Demo (FastAPI)

Three collaborating agents monitor a market price (Yahoo Finance with simulation fallback), decide whether to BUY/SELL/HOLD, and execute trades while persisting a log. A minimal dashboard shows the pipeline.

## Agents
- Market Monitor: pulls the latest price for a ticker via Yahoo Finance; falls back to simulated jitter if data is missing.
- Decision Maker: combines a trained logistic regression on historical Yahoo data with a rule-based band to decide BUY/SELL/HOLD with a reason.
- Execution Agent: places the trade (skips on HOLD), assigns a confirmation id, stores it to SQLite (`data/trading.db`), and logs the action.

Agents communicate in-process via shared state (`app/state.py`), and each step logs messages to expose the hand-offs.

## Run locally
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
# open http://127.0.0.1:8000/
```
First ML decision run will download the Kaggle dataset via `kagglehub` and cache a model in `data/models/`.

## API routes
- `POST /trade/run` — body `{ "symbol": "AAPL", "quantity": 10 }`; returns tick, decision, and trade (if executed).
- `GET /status` — latest price, decision, trade, counters.
- `GET /logs` — recent agent dialogue.
- `GET /trades` — persisted trades.
- `GET /docs` — auto-generated FastAPI docs.

## Dashboard
Open `/` to use the simple UI:
1. Enter ticker and quantity.
2. Click **Run Cycle** to trigger Monitor → Decision → Execution.
3. Watch the price, decision, execution box, and scrolling logs.

## Streamlit Frontend
- Start FastAPI: `uvicorn app.main:app --reload`
- In another shell: `streamlit run streamlit_app.py`
- Uses `API_BASE` (defaults to `http://127.0.0.1:8000`; override via Streamlit secrets) to call the same endpoints, showing status, logs, trades, and the last cycle response.
- Convenience: `python run.py` will start both FastAPI (port 8000) and Streamlit (port 8501) together; Ctrl+C to stop.

## Notes
- Yahoo Finance errors automatically trigger simulated prices so the demo keeps running.
- Trades persist to SQLite (`data/trading.db`); logs stay in memory (last 200 entries).
- Decision model trains a logistic regression on the Kaggle Yahoo Finance dataset (2018–2023) via `kagglehub` and caches it under `data/models/`.
