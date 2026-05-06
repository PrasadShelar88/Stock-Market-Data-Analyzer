# Stock Market Data Analyzer - Backend

FastAPI backend for fetching stock data, calculating returns, SMA20/SMA50, volatility, trend, CSV reports, and charts.

## Run

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open: http://127.0.0.1:8000/docs

## Important Endpoints

- `GET /health`
- `POST /api/refresh`
- `GET /api/analyze/{ticker}`
- `GET /api/chart/{ticker}`

## Educational Disclaimer

This project is for learning only and is not financial advice.
