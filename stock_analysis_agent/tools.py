import yfinance as yf


def get_stock_price(symbol: str) -> dict:

    symbol = symbol.strip().upper()
    ticker = yf.Ticker(symbol)
    try:
        if hasattr(ticker, "fast_info"):
            info = ticker.fast_info
            current = info.get("lastPrice")
            previous = info.get("previousClose")
        else:
            info = ticker.info or {}
            current = info.get("currentPrice")
            previous = info.get("regularMarketPreviousClose")

        if current is None and previous is None:
            return {"error": f"Could not load price data for {symbol}."}

        change = current - previous if current and previous else 0
        pct = (change / previous * 100) if previous else 0

        return {
            "symbol": symbol,
            "current_price": round(current, 2) if current else None,
            "previous_close": round(previous, 2) if previous else None,
            "change": round(change, 2),
            "change_percent": round(pct, 2),
        }
    except Exception as e:
        return {"error": f"Error fetching price for {symbol}: {e}"}


def get_historical_data(symbol: str, days: int = 30) -> dict:

    symbol = symbol.strip().upper()
    ticker = yf.Ticker(symbol)
    df = ticker.history(period=f"{max(1, days)}d")
    if df.empty:
        return {"error": f"No historical data found for {symbol}."}

    close = df["Close"].dropna()
    high = close.max()
    low = close.min()
    start_price = close.iloc[0]
    end_price = close.iloc[-1]
    change_pct = ((end_price - start_price) / start_price * 100) if start_price else 0

    # Last 5 days detail
    recent = df.tail(5)[["Open", "High", "Low", "Close", "Volume"]]
    recent_data = []
    for date, row in recent.iterrows():
        recent_data.append({
            "date": date.strftime("%Y-%m-%d"),
            "open": round(row["Open"], 2),
            "high": round(row["High"], 2),
            "low": round(row["Low"], 2),
            "close": round(row["Close"], 2),
            "volume": int(row["Volume"]),
        })

    return {
        "symbol": symbol,
        "period_days": days,
        "start_price": round(start_price, 2),
        "end_price": round(end_price, 2),
        "change_percent": round(change_pct, 2),
        "high": round(high, 2),
        "low": round(low, 2),
        "recent_prices": recent_data,
    }


def get_stock_fundamentals(symbol: str) -> dict:

    symbol = symbol.strip().upper()
    ticker = yf.Ticker(symbol)
    info = ticker.info or {}

    pe = info.get("trailingPE") or info.get("forwardPE")
    market_cap = info.get("marketCap")
    eps = info.get("trailingEps") or info.get("epsTrailingTwelveMonths")
    dividend_yield = info.get("dividendYield")
    fifty_two_high = info.get("fiftyTwoWeekHigh")
    fifty_two_low = info.get("fiftyTwoWeekLow")

    if not any([pe, market_cap, eps]):
        return {"error": f"No fundamentals available for {symbol}."}

    result = {"symbol": symbol}
    if pe is not None:
        result["pe_ratio"] = round(pe, 2)
    if market_cap is not None:
        result["market_cap"] = market_cap
    if eps is not None:
        result["eps"] = round(eps, 2)
    if dividend_yield is not None:
        result["dividend_yield_percent"] = round(dividend_yield * 100, 2)
    if fifty_two_high is not None:
        result["52_week_high"] = round(fifty_two_high, 2)
    if fifty_two_low is not None:
        result["52_week_low"] = round(fifty_two_low, 2)

    return result


def compare_stocks(symbols: str, days: int = 30) -> dict:

    symbol_list = [s.strip().upper() for s in symbols.split(",") if s.strip()]
    if len(symbol_list) < 2:
        return {"error": "Please provide at least two stock symbols separated by commas."}

    results = []
    for symbol in symbol_list:
        ticker = yf.Ticker(symbol)
        df = ticker.history(period=f"{max(1, days)}d")
        if df.empty:
            results.append({"symbol": symbol, "error": "no data"})
            continue
        close = df["Close"].dropna()
        if len(close) < 2:
            results.append({"symbol": symbol, "error": "not enough data"})
            continue
        start = close.iloc[0]
        end = close.iloc[-1]
        change = (end - start) / start * 100 if start else 0
        results.append({
            "symbol": symbol,
            "start_price": round(start, 2),
            "end_price": round(end, 2),
            "change_percent": round(change, 2),
        })

    return {"period_days": days, "stocks": results}
