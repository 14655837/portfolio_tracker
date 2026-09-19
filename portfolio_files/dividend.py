import numpy as np
import pandas as pd
import yfinance as yf
from .time_functions import find_today
from .get_portfolio import create_df
from .currency import eur_usd_on_dates, give_ticker_eur_used


def dividends_per_pos(df: pd.core.frame.DataFrame, pos_name: str) -> np.array:
    """Assumes a df of the transactions in Dutch.
    
    Finds all the dividedns since buy of the stock
    """
    # filter df to only relevant stock
    df_stock = df[df['Product'] == pos_name].copy()
    if len(df_stock) <= 0:
        print(f"Something went wrong with filtering df with {pos_name}")
        return 0
    
    first_date = min(df_stock['Datum'])
    if (type(first_date) != pd.Timestamp):
        first_date = pd.to_datetime(first_date, format="%d-%m-%Y")
    today = find_today()

    #dividends
    ticker = yf.Ticker(pos_name)
    dividend_data = ticker.dividends
    if dividend_data.index.tz is not None:
        dividend_data.index = dividend_data.index.tz_localize(None)
    #filter to only relevant dates
    relevant_data = (dividend_data.index > first_date) & (dividend_data.index <= today)
    relevant_dates = dividend_data.index[relevant_data]
    dividend_data = dividend_data[relevant_data]

    #find number of stocks on each dividend date
    tracker_list = []
    for date in dividend_data.index:
        # date = date.strftime('%d-%m-%Y')
        temp_df = df_stock[df_stock['Datum'] < date]
        num_stocks = sum(temp_df['Aantal'].values)
        tracker_list.append(num_stocks)

    tracker_list = np.array(tracker_list)
    dividend_per_time = np.array(dividend_data.values)

    assert(len(tracker_list) == len(dividend_per_time))
    assert(all(tracker_list >= 0))

    if len(dividend_data) > 0 and ticker.info.get("currency") == "USD":
            #TODO: GET USD ARRAY
            ticker_eur_usd = give_ticker_eur_used()
            eur_usd = eur_usd_on_dates(ticker_eur_usd, relevant_dates, usd_eur=True)
            eur_usd = np.array(list(eur_usd.values()))
            return tracker_list * dividend_per_time * eur_usd

    return tracker_list * dividend_per_time

def dividends_all_positions(df: pd.core.frame.DataFrame) -> dict:
    all_positions = list(set(df['Product'].values))

    if len(all_positions) > 0:
        assert(type(all_positions[0]) == str)

    dividend_info = dict()
    for pos in all_positions:
        dividend_info[pos] = dividends_per_pos(df, pos)

    assert(len(dividend_info) == len(all_positions))
    return dividend_info

#TODO: REMOVE FUNCTION!
def calc_total_div(dividend_info: dict) -> float:
    """Assumes a df of the transactions in Dutch.
    
    Calculates the dividend of all the positions together"""
    return sum([sum(info) for info in dividend_info.values()])

if __name__ == "__main__":
    print("Running dividend.py")
    print("____________________")

    transaction_data = create_df(r"C:\Users\Mikev\Personal\Nuttig\Beleggen\transactions\Transactions_10-9-26.csv")
    pos = 'MSFT'

    # for pos in set(transaction_data["Product"]):
    #     print(pos, ":  ")
    #     print(dividends_per_pos(transaction_data, pos))

    # div_pos1 = dividends_per_pos(transaction_data, pos)
    # print(f"Dividends earned on {pos}: {div_pos1}")
    dividends = dividends_all_positions(transaction_data)
    print(dividends)
    sum_of_dividends = calc_total_div(dividends)
    print(f"Dividends earned thusfar: {sum_of_dividends}")

