import numpy as np
import pandas as pd
import yfinance as yf
from datetime import datetime
# The following is only used for tests, so not dependend on
from .get_portfolio import create_df
from .time_functions import find_num_dates, find_all_dates, find_start_date_port, find_today
from .currency import find_all_eur_usd, give_ticker_eur_usd

#TODO: Check if the figures made are in euros!!!!!!!!!!!!!!!!!!!!!!!!

def all_transactions_to_num_etf(df, data_etf: dict, all_dates: list) -> np.array:
    """"""
    tracker = [0]
    transaction_dates = df["Datum"].dt.strftime("%d-%m-%Y").tolist()

    for date in all_dates:
        if date in transaction_dates:
            cur_date_df = df[df['Datum'] == pd.to_datetime(date, format="%d-%m-%Y")]
            num_append = -sum(cur_date_df['Waarde'].values) / data_etf[date]
            tracker.append(tracker[-1] + num_append)
        else:
            tracker.append(tracker[-1])

    #Since tracker was initialized with a zero at index 0, to be able to call
    # the previous value of the list, also if there was no previous, the first index
    # isn't part of the real list and shouldn't be part of the output.
    tracker = tracker[1:]
    return np.array(tracker)

def insert_all_dates_etf(data, all_dates: list) -> dict:

    filled_data = {}
    last_value = 0
    for key in all_dates:
        if key in data:
            last_value = data[key]
        filled_data[key] = last_value

    assert(len(filled_data) == len(all_dates))
    
    return filled_data

def all_input_to_etf(df, etf_name: str, all_dates: list, start_date, today) -> list:
    """Assumes that all the money went into a chosen ETF, 
    e.g the S&P 500. to be able to compare a portofolio to
    an ETF."""
    data_etf = yf.download(etf_name, start = start_date, end = today, auto_adjust = True)
    data_etf.index = [date.strftime("%d-%m-%Y") for date in data_etf.index]
    data_etf = {data_etf.index[i]: data_etf['Close'][etf_name].iloc[i] for i in range(len(data_etf))}
    data_etf = insert_all_dates_etf(data_etf, all_dates)

    all_transactions_num = all_transactions_to_num_etf(df, data_etf, all_dates)
    data_etf = np.array(list(data_etf.values()))

    assert(len(all_transactions_num) == len(data_etf))

    return all_transactions_num * data_etf

def all_input_to_etf_nochange(df, all_dates: list) -> np.array:
    """"""
    if not ("Datum" and "Waarde" in df.columns):
        return np.array([])
    
    tracker = [0]
    transaction_dates = df["Datum"].dt.strftime("%d-%m-%Y").tolist()

    for date in all_dates:
        if date in transaction_dates:
            cur_date_df = df[df['Datum'] == pd.to_datetime(date, format="%d-%m-%Y")]
            num_append = -sum(cur_date_df['Waarde'].values)
            tracker.append(tracker[-1] + num_append)
        else:
            tracker.append(tracker[-1])

    # The first index isn't part of the real list and shouldn't be part of the output.
    # That's because the tracker was initialized with a zero at index 0, to be able to 
    # call the previous value of the list when there is no previous one yet, 
    tracker = tracker[1:]

    assert(len(tracker) == len(all_dates))
    return np.array(tracker)

if __name__ == '__main__':
    print("Running performance_if_etf.py")
    print("______________________________")

    df = create_df(r"C:\Users\Mikev\Personal\Nuttig\Beleggen\transactions\Transactions_10-9-26.csv")
    today = find_today()
    start_date = find_start_date_port(df)
    print(start_date)
    num_dates = find_num_dates(today, start_date)
    print(num_dates)
    all_dates = find_all_dates(num_dates, start_date)
    print(len(all_dates))
    print(all_dates[:5])
    ticker_currency = give_ticker_eur_usd()
    eurusd_data = find_all_eur_usd(ticker_currency, num_dates, start_date)

    data_if_sandp = np.array(all_input_to_etf(df, 'VUSA.AS', all_dates, start_date, today))
    only_input_data = all_input_to_etf_nochange(df, all_dates)
    print(len(data_if_sandp), len(only_input_data))
    print(data_if_sandp[:5])
    print(only_input_data[5])

    change_data_frame = np.divide(
        (data_if_sandp - only_input_data),
        only_input_data,
        out=np.zeros_like(only_input_data, dtype=float),
        where=only_input_data != 0
    ) * 100
    print(len(change_data_frame) == num_dates)
    print(change_data_frame)