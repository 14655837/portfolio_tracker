import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
# functions used for testing
from get_portfolio import create_df
from time_functions import find_today, find_tommorow, find_start_date_port, decide_start_date, find_num_dates, find_all_dates
from positions import find_all_positions

# def insert_all_dates_yfdata(data, all_dates: list):
#     """"""
#     new_data = data.copy()

#     return

def insert_all_dates_stock_df(stock_df: pd.DataFrame, all_dates: list) -> pd.DataFrame:
    """
    Reindex a stock DataFrame (from yf.download) to include all dates in `all_dates`.
    Missing dates will be added, and values will be forward-filled.
    """
    stock_df = stock_df.copy()
    
    if not isinstance(stock_df.index, pd.DatetimeIndex):
        stock_df.index = pd.to_datetime(stock_df.index, dayfirst=True)

    full_df = stock_df.reindex(all_dates)
    full_df = full_df.ffill()


    # check
    assert len(full_df) == len(all_dates)

    return full_df

def create_ds_stock_prices(df, all_positions: list, all_dates: list, start_date: datetime) -> dict:
    """Creates a dict of dicts, where all the dicts inside the dicts are a date and the value of the
    close of the stock that day. The datastructure is filled with all the dates from start date untill today.
    And with all the stocks that are relevant for the portfolio, so all the occuring stocks in the df of
    transactions
    
    input: 
    df: the transactions of the portofolio in a pd dataframe
    all_positions: a list with all the positions that have occured in the df.
    all_dates: a list with all the dates from start date protfolio to today."""
    new_dict = dict()
    end_date = pd.to_datetime(all_dates[-1])

    all_dates_format_yf = pd.to_datetime(all_dates, dayfirst=True)
    assert(len(all_dates_format_yf) == len(all_dates))

    for pos in all_positions:
        yf_data = yf.download(pos, start = start_date, end = end_date, auto_adjust = True)
        yf_data = yf_data['Close']
        yf_data = insert_all_dates_stock_df(yf_data, all_dates_format_yf)
        assert(len(yf_data) == len(all_dates))
        # TODO: yf_data, should become a dict before inserting in new_dict
        #   Or it should become an np.array without the dates, and then have the dates as a seperate
        #   key: value pair in the dict! This seperate dates is probably the best option.
        new_dict[pos] = yf_data

    assert(len(new_dict) == len(all_positions))
    return new_dict

if __name__ == '__main__':
    print("Running create_datastructure.py")
    print("_________________________________")

    df = create_df("C:/Introgreen/Nuttig/Programming For fun/Transactions.csv")
    today = find_today()
    tomorrow = find_tommorow()
    start_date_port = find_start_date_port(df)
    start_date = decide_start_date('all', start_date_port)
    num_of_dates = find_num_dates(today, start_date)
    all_dates = find_all_dates(num_of_dates, start_date)
    all_positions = find_all_positions(df)

    # pos = "MSFT"
    # yf_data = yf.download(pos, start = start_date, end = today, auto_adjust = True)['Close']
    # all_dates_yf_format = pd.to_datetime(all_dates, dayfirst=True)
    # new_data = insert_all_dates_stock_df(yf_data, all_dates_yf_format)
    # print(new_data)

    new_ds = create_ds_stock_prices(df, all_positions, all_dates, start_date)
    #check
    bool_list = []
    for pos in all_positions:
        bool_list.append(all(np.array(new_ds[pos]) != np.nan))
        print((new_ds[pos]).keys())
    print(all(np.array(bool_list) != np.nan))