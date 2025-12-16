import json
from typing import Any, Dict, Optional

import requests
import streamlit as st

API_BASE = "http://127.0.0.1:8000"


def call_api(path: str, method: str = "GET", payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    url = f"{API_BASE}{path}"
    resp = requests.request(method, url, json=payload, timeout=30)
    resp.raise_for_status()
    return resp.json()


def run_cycle(symbol: str, qty: int) -> Dict[str, Any]:
    return call_api("/trade/run", method="POST", payload={"symbol": symbol, "quantity": qty})


def render_status():
    st.subheader("Latest Status")
    try:
        status = call_api("/status")
        st.json(status)
    except Exception as exc:
        st.error(f"Failed to fetch status: {exc}")


def render_logs():
    st.subheader("Agent Logs")
    try:
        logs = call_api("/logs").get("logs", [])
        st.code("\n".join(logs[-100:]), language="text")
    except Exception as exc:
        st.error(f"Failed to fetch logs: {exc}")


def render_trades():
    st.subheader("Recent Trades")
    try:
        trades = call_api("/trades").get("trades", [])
        if trades:
            st.dataframe(trades)
        else:
            st.info("No trades yet.")
    except Exception as exc:
        st.error(f"Failed to fetch trades: {exc}")


def main():
    st.set_page_config(page_title="Trading Agents Dashboard", layout="wide")
    st.title("Trading Agents (Streamlit)")
    st.caption("Market Monitor → Decision Maker → Execution Agent")

    with st.sidebar:
        st.header("Run Trade Cycle")
        symbol = st.text_input("Ticker", value="AAPL")
        qty = st.number_input("Quantity", min_value=1, value=5, step=1)
        if st.button("Run Cycle", use_container_width=True):
            try:
                result = run_cycle(symbol, qty)
                st.session_state["last_result"] = result
                st.success("Cycle executed")
            except Exception as exc:
                st.error(f"Run failed: {exc}")

        st.markdown("**API Base:**")
        st.code(API_BASE, language="text")

    col1, col2 = st.columns(2)
    with col1:
        render_status()
        render_trades()
    with col2:
        render_logs()
        st.subheader("Last Cycle Response")
        last = st.session_state.get("last_result")
        if last:
            st.json(last)
        else:
            st.info("No cycle run yet.")


if __name__ == "__main__":
    main()
