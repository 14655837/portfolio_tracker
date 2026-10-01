import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta

def give_ticker_eur_usd():
    """Returns the yahoo finance ticker of the exchange rate
    between eur and usd"""
    return yf.Ticker("EURUSD=X")

def decide_eur_usd(ticker) -> float:
    data = ticker.history(period="1d")
    eur_usd = data["Close"].iloc[-1]
    return eur_usd

def decide_usd_eur(ticker) -> float:
    usd_eur = 1 / decide_eur_usd(ticker)
    return usd_eur

def eur_usd_on_dates(ticker, dates: list, to_eur: bool = False) -> dict:
    dates = pd.to_datetime(dates)
    data = ticker.history(
        start=dates.min() - pd.Timedelta(days=7),  # buffer for weekends/holidays
        end=dates.max() + pd.Timedelta(days=1),    # end is exclusive
    )
    closes = data["Close"]
    tz = closes.index.tz
    for d in dates:
        if closes.index.tz is not None:
            if d.tzinfo is None:
                d = d.tz_localize(closes.index.tz)
            else:
                d = d.tz_convert(closes.index.tz)

    if to_eur:
        return {d.strftime("%Y-%m-%d"): 1 / closes.asof(d.tz_localize(tz)) for d in dates}
    else:
        return {d.strftime("%Y-%m-%d"): closes.asof(d.tz_localize(tz)) for d in dates}

def find_all_eur_usd(ticker, num_of_dates: int, start_date: str) -> list:
    data_exchange = ticker.history(period=f"{num_of_dates}d")

    tz = data_exchange.index.tz

    # Create a full range with identical timezone and length
    full_range = pd.date_range(
        start=start_date,
        periods = num_of_dates,
        tz=tz,
    )

    # Fill all the dates
    data_exchange = data_exchange.reindex(full_range).ffill()
    data_exchange = data_exchange['Close'].values
    assert len(data_exchange) == num_of_dates
    return data_exchange

if __name__ == '__main__':
    print("running currency.py")
    print("_____________________")

    ticker = give_ticker_eur_usd()
    eur_usd = decide_eur_usd(ticker)
    usd_eur = decide_usd_eur(ticker)
    print(f"1 USD = {usd_eur:.4f} EUR")
    print(f"1 EUR = {eur_usd:.4f} USD")
    today = str(datetime.today() + timedelta(days=-3)).split()[0]
    all_eur_usd = find_all_eur_usd(ticker, 993, today)
    print(all_eur_usd[:5])
