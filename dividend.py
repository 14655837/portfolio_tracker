import numpy as np
import pandas as pd
import yfinance as yf
from time_functions import datestr_to_correct_format
from get_portfolio import create_df


def dividends_per_pos(df: pd.core.frame.DataFrame, pos_name: str) -> float:
    """Assumes a df of the transactions in Dutch.
    
    Finds all the dividedns since buy of the stock
    """
    # filter df to only relevant stock
    df_stock = df[df['Product'] == pos_name].copy()
    if len(df_stock) <= 0:
        print(f"Something went wrong with filtering df with {pos_name}")
        return 0
    first_date = df_stock['Datum'].values[0]
    df_stock['Datum'] = pd.to_datetime(df_stock['Datum'], format="%d-%m-%Y")

    #dividends
    ticker = yf.Ticker(pos_name)
    dividend_data = ticker.dividends
    #filter to only relevant dates
    dividend_data = dividend_data[dividend_data.index > first_date]

    #find number of stocks on each dividend date
    tracker_list = []
    for date in dividend_data.index:
        date = date.strftime('%d-%m-%Y')
        temp_df = df_stock[df_stock['Datum'] < datestr_to_correct_format(date)]
        num_stocks = sum(temp_df['Aantal'].values)
        tracker_list.append(num_stocks)

    tracker_list = np.array(tracker_list)
    dividend_per_time = np.array(dividend_data.values)

    assert(len(tracker_list) == len(dividend_per_time))
    assert(all(tracker_list >= 0))

    return sum(tracker_list * dividend_per_time)

def calc_total_div(df: pd.core.frame.DataFrame) -> float:
    """Assumes a df of the transactions in Dutch.
    
    Calculates the dividend of all the psoitions together"""
    all_positions = list(set(df['Product'].values))
    all_positions.remove('CTEV')

    if len(all_positions) > 0:
        assert(type(all_positions[0]) == str)

    sum_of_dividend = sum([dividends_per_pos(df, pos) for pos in all_positions])
    assert(sum_of_dividend >= 0)

    return sum_of_dividend

if __name__ == "__main__":
    print("Running dividend.py")
    print("____________________")

    transaction_data = create_df("C:/Introgreen/Nuttig/Programming For fun/Transactions.csv")
    pos = 'VUSA.AS'
    div_pos1 = dividends_per_pos(transaction_data, pos)
    print(f"Dividends earned on {pos}: {div_pos1}")
    sum_of_dividends = calc_total_div(transaction_data)
    print(f"Dividends earned thusfar: {sum_of_dividends}")

