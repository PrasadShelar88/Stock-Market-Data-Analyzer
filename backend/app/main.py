from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pandas as pd
from app.database import init_db
from app.services.data_loader import refresh_market_data, save_candles
from app.services.analyzer import analyze_stock

app = FastAPI(title="Stock Market Data Analyzer API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class RefreshRequest(BaseModel):
    ticker: str = "AAPL"
    start: str = "2023-01-01"
    end: str | None = None
    use_yfinance: bool = True

@app.on_event("startup")
def startup():
    init_db()
    refresh_market_data("DEMO", use_yfinance=False)

@app.get("/")
def root():
    return {"message": "Stock Market Data Analyzer API is running", "docs": "/docs"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.post("/api/refresh")
def refresh(req: RefreshRequest):
    return refresh_market_data(req.ticker, req.start, req.end, req.use_yfinance)

@app.get("/api/analyze/{ticker}")
def analyze(ticker: str, days: int = 252):
    return analyze_stock(ticker, days)

@app.get("/api/chart/{ticker}")
def chart(ticker: str, days: int = 252):
    return analyze_stock(ticker, days)["data"]

@app.post("/api/upload-csv/{ticker}")
async def upload_csv(ticker: str, file: UploadFile = File(...)):
    df = pd.read_csv(file.file)
    df.columns = [c.lower().replace(" ", "_") for c in df.columns]
    if "ticker" not in df.columns:
        df["ticker"] = ticker.upper()
    save_candles(df[["ticker","date","open","high","low","close","adj_close","volume"]])
    return {"ok": True, "rows_saved": len(df), "ticker": ticker.upper()}
