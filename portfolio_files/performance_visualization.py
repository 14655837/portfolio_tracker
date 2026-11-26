import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from datetime import datetime, timedelta
from .time_functions import decide_ytd
# The following is only used for tests, so not dependend on
import yfinance as yf
from .get_portfolio import create_df, create_df_from_db
from .time_functions import find_num_dates, find_all_dates, find_start_date_port, find_today, decide_start_date, find_start_date_port
from .currency import find_all_eur_usd, give_ticker_eur_usd
from .positions import find_all_positions
from .performance import portfolio_input_and_value, avg_array_axis0
from .performance_if_etf import get_all_input_to_etf, create_data_etf

PROJECT_DIR = str(Path(__file__).resolve().parent.parent)

def calc_relative_performance(real_date: np.array, only_input_data: np.array) -> np.array:
    return np.divide(
                        (real_date - only_input_data),
                        only_input_data,
                        out=np.zeros_like(only_input_data, dtype=float),
                        where=only_input_data != 0
                    ) * 100

def calc_relative_performance_spec_start(real_date: np.array, only_input_data: np.array, time: str) -> np.array:
    options = {'All': None, '5 year': 365 * 5, '1 year': 365, 'ytd': None, '1 month': 31, '1 week': 7, '1 day': 1}
    if time not in options:
        print("Wrong option chosen in calc_relative_performance")
        return np.array([0])

    if time == 'ytd':
        current_date = str(datetime.today() + timedelta(days=-3)).split()[0]
        current_date = datetime.strptime(current_date, '%Y-%m-%d')
        ytd = decide_ytd(current_date)
        time_change_ytd = (current_date - ytd).days
        assert time_change_ytd <= 366
        options['ytd'] = time_change_ytd

    if time == 'All':
        performance = calc_relative_performance(real_date, only_input_data)
    else:
        performance_total = calc_relative_performance(real_date, only_input_data)
        days = options[time]
        performance = performance_total[-days:]

    return performance

def plot_value_vs_initial(value: np.array, initial: np.array, title: str) -> None:
    plt.figure(figsize=(8, 6))
    plt.plot(value, color = "blue")
    plt.plot(initial, color = "grey")
    plt.title(title)
    plt.xlabel("Time")
    plt.ylabel("Value (EUR)")
    plt.legend(["Portofolio value", "Invested capital"], loc="lower right")
    plt.savefig(PROJECT_DIR + "/figures/performance_figures/" + title + ".png", dpi=300, bbox_inches='tight')
    plt.close()

def plot_performance(performance_data: np.array, title: str) -> None:
    plt.plot(performance_data)
    plt.title(title)
    plt.xlabel("Time")
    plt.ylabel("Performance (%)")
    plt.savefig(PROJECT_DIR + "/figures/performance_figures/" + title + ".png", dpi=300, bbox_inches='tight')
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
    plt.savefig(PROJECT_DIR + "/figures/performance_figures/" + title + ".png", dpi=300, bbox_inches='tight')
    plt.close()

def create_all_performance_plots(df: pd.DataFrame, averages: np.array, averages_initial: np.array, 
                start_date: pd.Timestamp, today: str, all_dates: list[str], 
                    etfs: dict = {"VUSA.AS": "S&P 500", "VWRL.AS": "All World", "IAEX.AS": "AEX"}):
    """
    input:
    df is the pd.DataFrame of the portfolio itself.
    averages and averages_initial are both the output of avg_array_axis0 from the portfolio file,
        where it is about the average performance of the portfolio.
    start_date is the start_date of the portfolio
    today is the current date in string form
    all_dates are all the relevant dates for the protfolio in a list with strings"""
    plot_value_vs_initial(averages, averages_initial, "Value vs invested capital")
    performance = calc_relative_performance_spec_start(averages, averages_initial, 'All')
    plot_portfolio_perf(performance)

    for etf, name in etfs.items():
        etf_data = create_data_etf(etf, start_date, today, all_dates)
        num_etf_stocks, only_input_data = get_all_input_to_etf(df, etf_data, all_dates)
        data_if_etf = num_etf_stocks * np.array(list(etf_data.values()))
        performance_etf = calc_relative_performance_spec_start(data_if_etf, only_input_data, 'All')
        plot_portfolio_etf(performance_etf, etf_name= name)
        compare_perf_to_etf(performance, performance_etf, name)

if __name__ == '__main__':
    print("Running performance_visualization.py")
    print("_______________________________________")

    df = create_df_from_db()
    all_positons = find_all_positions(df)
    today = find_today()
    start_date = find_start_date_port(df)
    num_dates = find_num_dates(today, start_date)
    all_dates = find_all_dates(num_dates, start_date)

    ticker_currency = give_ticker_eur_usd()
    eurusd_data = find_all_eur_usd(ticker_currency, num_dates, start_date)
    all_values_all_stocks, original_input = portfolio_input_and_value(df, all_positons, num_dates, all_dates, eurusd_data, start_date)
    averages = avg_array_axis0(all_values_all_stocks)
    averages_initial = avg_array_axis0(original_input)

    create_all_performance_plots(df, averages, averages_initial, start_date, today, all_dates)