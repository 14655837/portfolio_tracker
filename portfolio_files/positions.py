import pandas as pd
import numpy as np
import warnings
import yfinance as yf
# The following imports is just for testing, so it's not depended
from .get_portfolio import create_df
from .time_functions import find_today, find_tommorow
from .currency import give_ticker_eur_usd, decide_usd_eur

# unit test
def test_all_positive(some_array: np.array) -> None:
    assert(all(some_array >= 0))

def find_num_stock_pos(df: pd.core.frame.DataFrame, stock_name: str) -> int:
    """Finds the current number of stocks for a position in the portofolio"""
    if "Product" and "Aantal" not in list(df.columns):
        return 0
    
    df_stock = df[df['Product'] == stock_name]
    return sum([num for num in df_stock['Aantal'].values])

def adjust_usd_to_euro(pos_dict: dict, df: pd.core.frame.DataFrame, usd_to_eur: float) -> dict:
    """Function adjust a value to euro from uds
    
    It assumes a dictionairy with position names and value of those positions.
    It also assumes that the df is a transaction table in a DeGiro format."""
    if "Product" and "Aantal" not in list(df.columns):
        return dict()

    for pos_name in pos_dict.keys():
        if df[df['Product'] == pos_name]['Currency'].values[0] == 'USD':
            pos_dict[pos_name] *= usd_to_eur
    return pos_dict

def calc_cur_pos_sizes(df_transactions: pd.core.frame.DataFrame, pos_names: list, start_date: str, end_date: str, usd_to_eur: float) -> dict:
    """Downnloads the data for all the positions from today till tommorow"""
    warnings.simplefilter(action='ignore', category=FutureWarning)

    data_dict = {pos: yf.download(pos, start = start_date, end = end_date, auto_adjust = True)['Close'][pos].iloc[-1] * find_num_stock_pos(df_transactions, pos) for pos in pos_names}
    data_dict_eur = adjust_usd_to_euro(data_dict, df_transactions, usd_to_eur)
    return data_dict_eur

def remove_empty_pos_dict(pos_dict: dict) -> dict:
    labels = list(pos_dict.keys())
    
    for pos_name in labels:
        if pos_dict[pos_name] == 0:
            pos_dict.pop(pos_name)

    return pos_dict

def sort_positions_dict(pos_dict: dict) -> dict:
    sorted_dict = dict(sorted(pos_dict.items(), key=lambda item: item[1], reverse=True))
    
    # Tests
    test_all_positive(np.array(list(sorted_dict.values())))

    return sorted_dict

def give_sorted_pos_dict(df_transactions: pd.core.frame.DataFrame, pos_names: list, start_date: str, end_date: str, usd_to_eur: float) -> dict:
    pos_dict = calc_cur_pos_sizes(df_transactions, pos_names, start_date, end_date, usd_to_eur)
    return sort_positions_dict(pos_dict)

def find_all_positions(df) -> list:
    if 'Product' not in df.columns:
        return []
    
    all_positions = list(set(df['Product']))
    if 'CTEV' in all_positions:
        all_positions.remove('CTEV')
        
    return all_positions

def give_ticker_pos(pos: str):
    """Returns the y finance ticker for a position"""
    ticker = yf.Ticker(pos)
    try:
        not ticker.history("1d").empty
    except ValueError:
        ticker = None

    return ticker

def give_ticker_dict_positions(all_positions: list):
    """Returns for all the positions in the input list the yf Ticker in a dict."""
    return {pos: give_ticker_pos(pos) for pos in all_positions}

if __name__ == '__main__':
    print("Running positions.py")
    print("______________________")

    #use other files to create the data needed to test
    df = create_df(r"C:\Users\Mikev\Personal\Nuttig\Beleggen\transactions\Transactions_10-9-26.csv")
    all_positions = find_all_positions(df)
    print(give_ticker_dict_positions(all_positions))
    # today = find_today()
    # tomorrow = find_tommorow()
    # ticker_uds_eur = give_ticker_eur_usd()
    # usd_eur = decide_usd_eur(ticker_uds_eur)

    # #test
    # pos_dict = calc_cur_pos_sizes(df, all_positions, start_date = today, end_date = tomorrow, usd_to_eur = usd_eur)
    # pos_dict_sorted = sort_positions_dict(pos_dict)
