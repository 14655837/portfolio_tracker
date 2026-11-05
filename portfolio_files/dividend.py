import numpy as np
import pandas as pd
import yfinance as yf
import matplotlib.pyplot as plt
from pathlib import Path
from datetime import datetime

from .time_functions import find_today
from .get_portfolio import create_df
from .currency import eur_usd_on_dates, give_ticker_eur_usd, decide_usd_eur
from .positions import find_all_positions, give_ticker_dict_positions

PROJECT_DIR = str(Path(__file__).resolve().parent.parent)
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
        temp_df = df_stock[df_stock['Datum'] < date]
        num_stocks = sum(temp_df['Aantal'].values)
        tracker_list.append(num_stocks)

    tracker_list = np.array(tracker_list)
    #dividend_per_time = np.array(dividend_data.values)

    assert(len(tracker_list) == len(dividend_data.values))
    assert(all(tracker_list >= 0))

    if len(dividend_data.values) > 0 and ticker.history_metadata["currency"] == "USD":
        ticker_eur_usd = give_ticker_eur_usd()
        fx_rates = eur_usd_on_dates(ticker_eur_usd, relevant_dates, to_eur=True)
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
    
    Calculates the dividend of all the positions together.
    
    >>> float(round(calc_total_div({'NFLX': ({pd.Timestamp('2024-06-13 09:30:00'): 1.2, 
    ... pd.Timestamp('2024-06-19 09:30:00'): 1.2}, np.array([2, 2], dtype=np.float64)),
    ... 'BABA': ({pd.Timestamp('2024-06-13 09:30:00'): 
    ... np.float64(1.5351679396811302), pd.Timestamp('2025-06-12 09:30:00'): 
    ... np.float64(1.7377200333639609), pd.Timestamp('2026-06-11 09:30:00'): 
    ... np.float64(0.9102240094097408)}, np.array([5, 3, 3], dtype=np.int16))}), 2))
    20.42
    >>> float(round(calc_total_div({})))
    0.0
    """
    sum_dividends = 0
    positions = list(dividend_data.keys())
    for pos in positions:
        data, num = dividend_data[pos]
        sum_dividends += sum(np.array(list(data.values())) * np.array(num))
    return sum_dividends

def dividends_per_year(dividend_data: dict) -> dict:
    """Assumes as input the output of the function 
    dividends_all_positions().
    
    >>> dividends_per_year({'NFLX': ({pd.Timestamp('2024-06-13 09:30:00'): 1.2, 
    ... pd.Timestamp('2024-06-19 09:30:00'): 1.2}, np.array([2, 2], dtype=np.float64)),
    ... 'BABA': ({pd.Timestamp('2024-06-13 09:30:00'): 
    ... np.float64(1.53), pd.Timestamp('2025-06-12 09:30:00'): 
    ... np.float64(1.74), pd.Timestamp('2026-06-11 09:30:00'): 
    ... np.float64(0.91)}, np.array([5, 3, 3], dtype=np.int16))})
    {'2024': [('NFLX', np.float64(4.8)), ('BABA', np.float64(7.65))], '2025': [('BABA', np.float64(5.22))], '2026': [('BABA', np.float64(2.73))]}
    >>> dividends_per_year({})
    {}
    """
    positions = list(dividend_data.keys())
    yearly_div = dict() #tracker of the dividend values every year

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
                yearly_div[year] += [(pos, div_value)]
            else:
                yearly_div[year] = [(pos, div_value)]
    yearly_div = {str(year): values for year, values in yearly_div.items()}
    return dict(sorted(yearly_div.items()))

def calc_div_per_year(yearly_div: dict) -> dict[str: int]:
    """The function calculates the dividend of every year
    
    Assumes the output of the dividends_per_year.
    
    >>> calc_div_per_year({
    ...     "2022": [("O", 2.2), ("VUSA.AS", 22.1)],
    ...     "2023": [("O", 2.3), ("VWRL.AS", 3.5)]
    ... })
    {'2022': 24.3, '2023': 5.8}
    """
    years = list(yearly_div.keys())
    yearly_value = {year: 0.0 for year in years} #tracker of the dividend value every year
    for year in years:
        for _, dividend in yearly_div[year]:
            yearly_value[year] += dividend

    # rounding so that when this dict is used for printing it looks more pretty.
    return {year: round(value, 2) for year, value in yearly_value.items()}

def div_per_year_plot(yearly_div: dict) -> None:
    """Plots out the dividends earned per year"""
    years = list(yearly_div.keys())
    positions =  sorted({
        pos
        for year in yearly_div.values()
        for pos, _ in year
    })

    bottom = np.array([0.0 for _ in years])
    for pos in positions:
        values = [sum([value for stock, value in yearly_div[year] if stock == pos]) 
                  for year in years]
        plt.bar(years, values, bottom = bottom, label = pos)
        bottom += np.array(values)
    plt.ylabel("Dividends earned (EUR)")
    plt.title("Dividends earned per year")
    plt.legend()
    plt.savefig(PROJECT_DIR + '/figures/dividend_figures/div_per_year.png', 
                dpi=300, bbox_inches='tight')
    plt.close()

def retrieve_div_date(ticker):
    """
    """
    if type(ticker) != yf.ticker.Ticker:
        return None
    
    try:
        ex_div = ticker.info.get("exDividendDate")
    except Exception:
        return None

    if not ex_div:
        return None

    return ex_div

def dividends_coming(ticker_dict: dict, today) -> dict[list[tuple[str, float]]]:
    """ Find and return all the announced upcoming dividends
    """
    # Add the number of stocks so it can be multiplied and the whole amount is shown!
    upcoming_div_dict = dict()
    today = datetime.strptime(today, "%Y-%m-%d").date()

    for pos, ticker in ticker_dict.items():
        ex_div = retrieve_div_date(ticker)

        if ex_div:
            ex_div = datetime.fromtimestamp(ex_div).date()
            if ex_div > today:
                dividend_rate = ticker.info.get("dividendRate")
                ticker_usd = give_ticker_eur_usd()
                usd_eur = decide_usd_eur(ticker_usd)
                upcoming_div_dict[ex_div] = upcoming_div_dict.get(ex_div, []) + [
                    (pos, dividend_rate * usd_eur)]

    return dict(sorted(upcoming_div_dict.items()))

if __name__ == "__main__":
    print("Running dividend.py")
    print("____________________")

    transaction_data = create_df(r"C:\Users\Mikev\Personal\Nuttig\Beleggen\transactions\Transactions_10-9-26.csv")

    dividends = dividends_all_positions(transaction_data)
    div_per_year = dividends_per_year(dividends)
    div_per_year_plot(div_per_year)
    sum_of_dividends = calc_total_div(dividends)

    all_positions = find_all_positions(transaction_data)
    ticker_dict = give_ticker_dict_positions(all_positions)

    print(dividends_coming(ticker_dict))

    import doctest
    doctest.testmod(verbose=True)
