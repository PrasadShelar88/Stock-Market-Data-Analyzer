from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from app.database import BASE_DIR, get_connection
from app.services.data_loader import read_candles

def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["daily_return"] = df["close"].pct_change().fillna(0)
    df["sma20"] = df["close"].rolling(window=20, min_periods=1).mean()
    df["sma50"] = df["close"].rolling(window=50, min_periods=1).mean()
    df["volatility20"] = df["daily_return"].rolling(window=20, min_periods=2).std().fillna(0) * np.sqrt(252)
    df["trend"] = np.where(df["sma20"] >= df["sma50"], "Bullish", "Bearish")
    return df

def summarize(df: pd.DataFrame, ticker: str) -> dict:
    start_price = float(df["close"].iloc[0])
    end_price = float(df["close"].iloc[-1])
    total_return = (end_price / start_price - 1) if start_price else 0
    summary = {
        "ticker": ticker.upper(),
        "start_date": str(df["date"].iloc[0]),
        "end_date": str(df["date"].iloc[-1]),
        "start_price": round(start_price, 2),
        "end_price": round(end_price, 2),
        "total_return_pct": round(total_return * 100, 2),
        "avg_daily_return_pct": round(float(df["daily_return"].mean()) * 100, 4),
        "volatility_pct": round(float(df["daily_return"].std() * np.sqrt(252)) * 100, 2),
        "highest_close": round(float(df["close"].max()), 2),
        "lowest_close": round(float(df["close"].min()), 2),
        "latest_sma20": round(float(df["sma20"].iloc[-1]), 2),
        "latest_sma50": round(float(df["sma50"].iloc[-1]), 2),
        "trend": str(df["trend"].iloc[-1]),
    }
    conn = get_connection()
    conn.execute("""INSERT INTO analysis_runs(ticker,start_date,end_date,total_return,volatility,avg_daily_return,highest_close,lowest_close,trend)
                 VALUES(?,?,?,?,?,?,?,?,?)""", (summary["ticker"], summary["start_date"], summary["end_date"], summary["total_return_pct"], summary["volatility_pct"], summary["avg_daily_return_pct"], summary["highest_close"], summary["lowest_close"], summary["trend"]))
    conn.commit(); conn.close()
    return summary

def save_outputs(df: pd.DataFrame, ticker: str) -> dict:
    out_dir = BASE_DIR / "outputs"; rep_dir = BASE_DIR / "reports"
    out_dir.mkdir(exist_ok=True); rep_dir.mkdir(exist_ok=True)
    csv_path = rep_dir / f"{ticker.upper()}_analysis.csv"
    df.to_csv(csv_path, index=False)
    chart_path = out_dir / f"{ticker.upper()}_price_sma_chart.png"
    plt.figure(figsize=(11, 5))
    plt.plot(pd.to_datetime(df["date"]), df["close"], label="Close")
    plt.plot(pd.to_datetime(df["date"]), df["sma20"], label="SMA 20")
    plt.plot(pd.to_datetime(df["date"]), df["sma50"], label="SMA 50")
    plt.title(f"{ticker.upper()} Price Trend with Moving Averages")
    plt.xlabel("Date"); plt.ylabel("Price"); plt.legend(); plt.tight_layout()
    plt.savefig(chart_path); plt.close()
    return {"csv_report": str(csv_path), "chart": str(chart_path)}

def analyze_stock(ticker: str, days: int = 252) -> dict:
    df = add_indicators(read_candles(ticker, days))
    summary = summarize(df, ticker)
    files = save_outputs(df, ticker)
    records = df.replace({np.nan: None}).tail(days).to_dict(orient="records")
    return {"summary": summary, "data": records, "files": files, "disclaimer": "Educational project only. Not financial advice."}
