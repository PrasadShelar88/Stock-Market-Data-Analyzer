from app.services.data_loader import refresh_market_data
from app.services.analyzer import analyze_stock

if __name__ == "__main__":
    ticker = input("Enter ticker symbol (example AAPL or DEMO): ").strip().upper() or "DEMO"
    refresh = input("Use Yahoo Finance if internet is available? (y/n): ").strip().lower() == "y"
    print(refresh_market_data(ticker, use_yfinance=refresh))
    result = analyze_stock(ticker)
    print("\nSummary:")
    for key, value in result["summary"].items():
        print(f"{key}: {value}")
    print("\nGenerated files:", result["files"])
    print(result["disclaimer"])
