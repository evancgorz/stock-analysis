from __future__ import annotations

import pandas as pd
import yfinance as yf

SP500_REFERENCE_TICKER = "^SP500TR"

def download_market_data(start_date: pd.Timestamp, end_date: pd.Timestamp) -> pd.DataFrame:
    raw = yf.download(
        ["TQQQ", "VOO", "QQQ", SP500_REFERENCE_TICKER],
        start=start_date.strftime("%Y-%m-%d"),
        end=(end_date + pd.Timedelta(days=1)).strftime("%Y-%m-%d"),
        auto_adjust=True,
        progress=False,
    )

    if raw.empty:
        raise ValueError("No data returned from yfinance.")

    closes = raw["Close"].rename(
        columns={"TQQQ": "tqqq_close", "VOO": "voo_close", "QQQ": "qqq_close", SP500_REFERENCE_TICKER: "spx_close"}
    )
    opens = raw["Open"].rename(
        columns={"TQQQ": "tqqq_open", "VOO": "voo_open", "QQQ": "qqq_open", SP500_REFERENCE_TICKER: "spx_open"}
    )
    highs = raw["High"].rename(
        columns={"TQQQ": "tqqq_high", "VOO": "voo_high", "QQQ": "qqq_high", SP500_REFERENCE_TICKER: "spx_high"}
    )
    lows = raw["Low"].rename(
        columns={"TQQQ": "tqqq_low", "VOO": "voo_low", "QQQ": "qqq_low", SP500_REFERENCE_TICKER: "spx_low"}
    )
    data = pd.concat([opens, highs, lows, closes], axis=1).dropna().copy()
    data.index = pd.to_datetime(data.index)
    return data.sort_index()
