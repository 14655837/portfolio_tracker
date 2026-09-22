import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
from datetime import datetime, timedelta
from .time_functions import decide_ytd
# The following is only used for tests, so not dependend on
import yfinance as yf
from .get_portfolio import create_df
from .time_functions import find_num_dates, find_all_dates, find_start_date_port, find_today, decide_start_date, find_start_date_port
from .currency import find_all_eur_usd, give_ticker_eur_used
from .positions import find_all_positions
from .performance import keep_track_of_original_input2, portfolio_input_and_value, avg_array_axis0
from .performance_if_etf import all_input_to_etf, all_input_to_etf_nochange

PROJECT_DIR = str(Path(__file__).resolve().parent.parent)

def calc_relative_performance(real_date: np.array, only_input_data: np.array) -> np.array:
    # return (real_date - only_input_data) / only_input_data * 100
    return np.divide(
                        (real_date - only_input_data),
                        only_input_data,
                        out=np.zeros_like(only_input_data, dtype=float),
                        where=only_input_data != 0
                    ) * 100

def calc_relative_performance_spec_start(real_date: np.array, only_input_data: np.array, time: str) -> np.array:
    # if not all(only_input_data != 0):
    #     print("0 inside func")
    #     return np.array([0])
    
    options = {'All': None, '5 year': 365 * 5, '1 year': 365, 'ytd': None, '1 month': 31, '1 week': 7, '1 day': 1}
    if time not in options:
        print("Wrong option chosen in calc_relative_performance")

    current_date = str(datetime.today() + timedelta(days=-3)).split()[0]
    current_date = datetime.strptime(current_date, '%Y-%m-%d')
    ytd = decide_ytd(current_date)
    time_change_ytd = (current_date - ytd).days
    assert time_change_ytd <= 366
    options['ytd'] = time_change_ytd

    if time == 'All':
        #performance = (real_date - only_input_data) / only_input_data * 100
        performance = calc_relative_performance(real_date, only_input_data)
    else:
        #performance_total = (real_date - only_input_data) / only_input_data * 100
        performance_total = calc_relative_performance(real_date, only_input_data)
        days = options[time]
        #start = performance_total[-days]
        performance = performance_total[-days:]
    return performance

def plot_performance(performance_data: np.array, title: str) -> None:
    plt.plot(performance_data)
    plt.title(title)
    plt.xlabel("Time")
    plt.ylabel("Performance (%)")
    plt.savefig(PROJECT_DIR + "/performance_figures/" + title + ".png", dpi=300, bbox_inches='tight')
    plt.close()

def plot_portfolio_perf(performance_data: np.array) -> None:
    plot_performance(performance_data, title="Performance of your portfolio in %")

def plot_portfolio_etf(performance_data: np.array, etf_name: str) -> None:
    title = "Performance if all went into " + etf_name
    plot_performance(performance_data, title=title)

def compare_perf_to_etf(performance_port: np.array, performance_etf: np.array, etf_name: str) -> None:
    plt.plot(performance_port, color = 'red')
    plt.plot(performance_etf, color = 'blue')
    plt.legend(["My porotofolio", etf_name], loc="lower right")
    title = "Your portofolio vs " + etf_name
    plt.title(title)
    plt.xlabel("Number of days")
    plt.ylabel("Procent in profit or loses")
    plt.savefig(PROJECT_DIR + "/performance_figures/" + title + ".png", dpi=300, bbox_inches='tight')
    plt.close()

if __name__ == '__main__':
    print("Running performance_visualization.py")
    print("_______________________________________")

    df = create_df(r"C:\Users\Mikev\Personal\Nuttig\Beleggen\transactions\Transactions_10-9-26.csv")
    today = find_today()
    start_date = find_start_date_port(df)
    start_date_port = find_start_date_port(df)
    start_date_vis = decide_start_date('1 year', start_date_port)
    print(start_date_vis)
    num_dates = find_num_dates(today, start_date)
    all_dates = find_all_dates(num_dates, start_date)
    ticker_currency = give_ticker_eur_used()
    eurusd_data = find_all_eur_usd(ticker_currency, num_dates, start_date)

    # Portfolio 
    all_positons = find_all_positions(df)
    all_values_all_stocks, original_input = portfolio_input_and_value(df, all_positons, num_dates, all_dates, eurusd_data, start_date)
    print(all_values_all_stocks)
    print(original_input)
    averages = avg_array_axis0(all_values_all_stocks)
    averages_initial = avg_array_axis0(original_input)
    performance = calc_relative_performance_spec_start(averages, averages_initial, 'All')
    plot_portfolio_perf(performance)

    # ETF:
    data_if_sandp = np.array(all_input_to_etf(df, 'VUSA.AS', all_dates, start_date, today))
    only_input_data = all_input_to_etf_nochange(df, all_dates)
    performance_etf = calc_relative_performance_spec_start(data_if_sandp, only_input_data, 'All')
    plot_portfolio_etf(performance_etf, etf_name= "S&P 500")

    compare_perf_to_etf(performance, performance_etf, "S&P 500")

    data_if_vwrl = np.array(all_input_to_etf(df, 'VWRL.AS', all_dates, start_date, today))
    only_input_data = all_input_to_etf_nochange(df, all_dates)
    performance_vwrl = calc_relative_performance_spec_start(data_if_vwrl, only_input_data, 'All')
    plot_portfolio_etf(performance_vwrl, etf_name= "All World")

    compare_perf_to_etf(performance, performance_vwrl, "All World")

    data_if_AEX = np.array(all_input_to_etf(df, 'IAEX.AS', all_dates, start_date, today))
    only_input_data = all_input_to_etf_nochange(df, all_dates)
    performance_AEX = calc_relative_performance_spec_start(data_if_AEX, only_input_data, 'All')
    plot_portfolio_etf(performance_AEX, etf_name= "AEX")

    compare_perf_to_etf(performance, performance_AEX, "AEX")
