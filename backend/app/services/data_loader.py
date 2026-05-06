from pathlib import Path
import datetime as dt
import pandas as pd
from app.database import get_connection, BASE_DIR

REQUIRED_COLUMNS = ["ticker","date","open","high","low","close","adj_close","volume"]

def _normalize_yfinance(df: pd.DataFrame, ticker: str) -> pd.DataFrame:
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = [c[0].lower().replace(" ", "_") for c in df.columns]
    else:
        df.columns = [str(c).lower().replace(" ", "_") for c in df.columns]
    df = df.reset_index()
    df.columns = [str(c).lower().replace(" ", "_") for c in df.columns]
    if "date" not in df.columns and "datetime" in df.columns:
        df = df.rename(columns={"datetime":"date"})
    if "adj_close" not in df.columns:
        df["adj_close"] = df.get("close")
    df["ticker"] = ticker.upper()
    df["date"] = pd.to_datetime(df["date"]).dt.date.astype(str)
    return df[REQUIRED_COLUMNS]

def fetch_from_yfinance(ticker: str, start: str, end: str | None = None) -> pd.DataFrame:
    import yfinance as yf
    data = yf.download(ticker, start=start, end=end or dt.date.today().isoformat(), progress=False, auto_adjust=False)
    if data.empty:
        raise ValueError(f"No market data returned for {ticker}")
    return _normalize_yfinance(data, ticker)

def load_csv_fallback(ticker: str = "DEMO") -> pd.DataFrame:
    path = BASE_DIR / "data" / "sample_prices.csv"
    df = pd.read_csv(path)
    df["ticker"] = df["ticker"].str.upper()
    if ticker.upper() != "DEMO":
        # Reuse demo curve for unavailable tickers so the app still works offline.
        df["ticker"] = ticker.upper()
    return df[REQUIRED_COLUMNS]

def save_candles(df: pd.DataFrame) -> int:
    conn = get_connection()
    rows = [tuple(row) for row in df[REQUIRED_COLUMNS].itertuples(index=False, name=None)]
    conn.executemany("""
        INSERT OR REPLACE INTO candles(ticker,date,open,high,low,close,adj_close,volume)
        VALUES(?,?,?,?,?,?,?,?)
    """, rows)
    conn.commit(); conn.close()
    return len(rows)

def refresh_market_data(ticker: str, start: str = "2023-01-01", end: str | None = None, use_yfinance: bool = True) -> dict:
    try:
        df = fetch_from_yfinance(ticker, start, end) if use_yfinance else load_csv_fallback(ticker)
        source = "yfinance" if use_yfinance else "csv_fallback"
    except Exception as exc:
        df = load_csv_fallback(ticker)
        source = f"csv_fallback ({exc})"
    count = save_candles(df)
    return {"ticker": ticker.upper(), "rows_saved": count, "source": source}

def read_candles(ticker: str, days: int = 252) -> pd.DataFrame:
    conn = get_connection()
    df = pd.read_sql_query("""
        SELECT * FROM candles WHERE ticker = ? ORDER BY date DESC LIMIT ?
    """, conn, params=(ticker.upper(), days))
    conn.close()
    if df.empty:
        refresh_market_data(ticker, use_yfinance=False)
        return read_candles(ticker, days)
    return df.sort_values("date").reset_index(drop=True)
