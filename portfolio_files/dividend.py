import numpy as np
import pandas as pd
import yfinance as yf
import matplotlib.pyplot as plt 

from .time_functions import find_today
from .get_portfolio import create_df
from .currency import eur_usd_on_dates, give_ticker_eur_used

#TODO: Somewhere is a mistake in the calculation of dividends, Try to fix it

def dividends_per_pos(df: pd.core.frame.DataFrame, pos_name: str) -> tuple[dict, np.array]:
    """Assumes a df of the transactions in Dutch.
    
    Finds all the dividends since buy of the stock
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
    #dividend_per_time = np.array(dividend_data.values)

    assert(len(tracker_list) == len(dividend_data.values))
    assert(all(tracker_list >= 0))

    if len(dividend_data.values) > 0 and ticker.history_metadata["currency"] == "USD":
            ticker_eur_usd = give_ticker_eur_used()
            fx_rates = eur_usd_on_dates(ticker_eur_usd,relevant_dates,to_eur=True)
            values = np.array([
                dividend_data[date] * fx_rates[date.strftime("%Y-%m-%d")]
                for date in relevant_dates
            ])

            keys = list(dividend_data.keys())
            new_dividend_data = dict()
            for i in range(len(keys)):
                new_dividend_data[keys[i]] = values[i]
            dividend_data = new_dividend_data

    if type(dividend_data) != dict:
        dividend_data = dict(dividend_data)

    return dividend_data, tracker_list

def dividends_all_positions(df: pd.core.frame.DataFrame) -> dict:
    """Find all the dividends of the positions (past and current) in 
    the portfolio. Returns a dict, with as keys the positions and as
    values a dict with the dates and value of the dividends and a
    np.array with the number of stocks of that position during every
    dividend date."""
    all_positions = list(set(df['Product'].values))

    if len(all_positions) > 0:
        assert(type(all_positions[0]) == str)

    dividend_info = dict()
    for pos in all_positions:
        dividend_info[pos] = dividends_per_pos(df, pos)

    assert(len(dividend_info) == len(all_positions))
    return dividend_info

def calc_total_div(dividend_data: dict) -> float:
    """Assumes a df of the transactions in Dutch.
    
    Calculates the dividend of all the positions together,"""
    sum_dividends = 0
    positions = list(dividend_data.keys())
    for pos in positions:
        data, num = dividend_data[pos]
        sum_dividends += sum(np.array(list(data.values())) * np.array(num))
    return sum_dividends

def dividends_per_year(dividend_data: dict) -> dict:
    """Assumes as input the output of the function 
    dividends_all_positions()."""
    positions = list(dividend_data.keys())
    yearly_div = dict() #tracker of the dividend value every year

    for pos in positions:
        data, num = dividend_data[pos]
        dates = list(data.keys())
        values = list(data.values())
        assert(len(dates) == len(num) == len(values))

        values = np.array(values)
        unique_years = np.unique([date.year for date in dates])

        for year in unique_years:
            index_of_year = [date.year == year for date in dates]
            div_value = sum(values[index_of_year] * num[index_of_year])
            if year in yearly_div.keys():
                yearly_div[year] += div_value
            else:
                yearly_div[year] = div_value

    return dict(sorted(yearly_div.items()))

def div_per_year_plot(yearly_div: dict) -> None:
    """Plots out the dividends earned per year"""
    plt.Figure()
    years = [str(year) for year in yearly_div.keys()]
    plt.bar(years, list(yearly_div.values()))
    plt.show()

def dividends_coming():
    pass

if __name__ == "__main__":
    print("Running dividend.py")
    print("____________________")

    transaction_data = create_df(r"C:\Users\Mikev\Personal\Nuttig\Beleggen\transactions\Transactions_10-9-26.csv")

    dividends = dividends_all_positions(transaction_data)
    div_per_year = dividends_per_year(dividends)
    div_per_year_plot(div_per_year)
    sum_of_dividends = calc_total_div(dividends)
    print(f"Dividends earned thusfar: {sum_of_dividends}")

