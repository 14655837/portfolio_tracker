#TODO:
# Possiblle:
#   Use API from AI (chatgpt) to generate for all relevant companies in what category they fall (growth, GARP, dividend, Turn around, value, wide spread ETF)

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import yfinance as yf
from portfolio_tracker.portfolio_files.get_portfolio import create_df
from portfolio_tracker.portfolio_files.positions import find_all_positions, calc_cur_pos_sizes, sort_positions_dict, remove_empty_pos_dict
from portfolio_tracker.portfolio_files.time_functions import find_today, find_tommorow, find_start_date_port, find_num_dates, find_all_dates
from portfolio_tracker.portfolio_files.currency import give_ticker_eur_used, decide_usd_eur, find_all_eur_usd
from portfolio_tracker.portfolio_files.pie_visualization import pie_plot_all
from portfolio_tracker.portfolio_files.performance import keep_track_of_original_input2, portfolio_input_and_value, avg_array_axis0
from portfolio_tracker.portfolio_files.performance_if_etf import all_input_to_etf, all_input_to_etf_nochange
from portfolio_tracker.portfolio_files.performance_visualization import calc_relative_performance_spec_start, plot_portfolio_perf, plot_portfolio_etf
# for app, according to https://medium.com/analytics-vidhya/how-to-build-your-first-desktop-application-in-python-7568c7d74311
import sys
import os

from PySide6.QtWidgets import QApplication, QWidget, QMainWindow, QLabel
from portfolio_tracker.UI.main_window import run_app

#TODO: Set all the vizualisations to save, instead of show. When testing I can always put them back to show (I think complete)
#TODO: Check if the etf performance figures made are in euros

def run_portfolio(file_name: str) -> None:
    df = create_df(file_name)
    print(df.head())
    return None

if __name__ == "__main__":
    print("step 1")
    bool_run_app = True
    #df = create_df(r"C:\Users\Mikev\Personal\Nuttig\Beleggen\transactions\port_transactions_26_2_26.csv")
    #df = create_df(r"C:\Users\Mikev\Personal\Nuttig\Programming For fun\Transactions.csv")

    if bool_run_app == False:
        df = create_df(r"C:\Users\Mikev\Personal\Nuttig\Beleggen\transactions\Transactions_10-9-26.csv")
        print("step 2")
        all_positions = find_all_positions(df)
        today = find_today()
        tomorrow = find_tommorow()
        start_date = find_start_date_port(df)

        ticker_uds_eur = give_ticker_eur_used()
        usd_eur = decide_usd_eur(ticker_uds_eur)
        num_dates = find_num_dates(today, start_date)
        all_dates = find_all_dates(num_dates, start_date)
        ticker_currency = give_ticker_eur_used()
        eurusd_data = find_all_eur_usd(ticker_currency, num_dates, start_date)

        pos_dict = calc_cur_pos_sizes(df, all_positions, start_date = today, end_date = tomorrow, usd_to_eur = usd_eur)
        pos_dict_sorted = sort_positions_dict(pos_dict)
        pos_dict_sorted_current = remove_empty_pos_dict(pos_dict_sorted)

        pie_plot_all(pos_dict_sorted_current)
        print("step 3")
        # Portfolio 
        all_values_all_stocks, original_input = portfolio_input_and_value(df, all_positions, num_dates, all_dates, eurusd_data, start_date)
        averages = avg_array_axis0(all_values_all_stocks)
        averages_initial = avg_array_axis0(original_input)
        performance = calc_relative_performance_spec_start(averages, averages_initial, 'All')
        plot_portfolio_perf(performance)

        data_if_sandp = np.array(all_input_to_etf(df, 'VUSA.AS', all_dates, start_date, today))
        only_input_data = all_input_to_etf_nochange(df, all_dates)
        performance_etf = calc_relative_performance_spec_start(data_if_sandp, only_input_data, 'All')
        plot_portfolio_etf(performance_etf, etf_name= "S&P 500")

    print("step 4")
    if bool_run_app == False:
        print("Running main.py")
        print("_________________")
        run_portfolio("C:/Introgreen/Nuttig/Programming For fun/Transactions.csv")
    else:
        run_app(r"C:\Users\Mikev\Personal\Nuttig\Beleggen\transactions\Transactions_10-9-26.csv")
        