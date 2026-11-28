from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout,
    QPushButton, QLabel, QHBoxLayout,
    QApplication, QTableView, QStackedWidget,
    QScrollArea, QFrame
)
from PySide6.QtCore import QSize, Qt, QAbstractTableModel
from portfolio_tracker.UI.layout_color import Color
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PySide6.QtGui import QPixmap, QColor
from pathlib import Path
import sys
import os
import pandas as pd
import pickle
import time

from portfolio_tracker.portfolio_files.get_portfolio import create_df_from_db, create_df
from portfolio_tracker.portfolio_files.profits_per_pos import make_dict_index_tran_per_pos, average_order_price
from portfolio_tracker.portfolio_files.time_functions import find_num_dates, find_all_dates, find_start_date_port, find_today, find_tommorow
from portfolio_tracker.portfolio_files.currency import find_all_eur_usd, give_ticker_eur_usd, decide_usd_eur
from portfolio_tracker.portfolio_files.positions import find_all_positions, give_sorted_pos_dict, give_ticker_dict_positions
from portfolio_tracker.portfolio_files.dividend import dividends_all_positions, calc_total_div, dividends_coming, div_per_year_plot, dividends_per_year
from portfolio_tracker.portfolio_files.taken_profits import calc_profits_pos_dict, calc_profit_total, calc_tranasaction_costs
from portfolio_tracker.portfolio_files.load_stock_date import get_information_all
from portfolio_tracker.portfolio_files.performance import keep_track_of_original_input, portfolio_input_and_value, avg_array_axis0
from portfolio_tracker.portfolio_files.performance_visualization import create_all_performance_plots
from portfolio_tracker.portfolio_files.pie_visualization import create_all_pie_plots
from portfolio_tracker.portfolio_files.treemap import create_treemap

from portfolio_tracker.database.database import get_connection, initialize_database

from portfolio_tracker.UI.pages.home_page import home_page
from portfolio_tracker.UI.pages.pie_page import pie_page
from portfolio_tracker.UI.pages.perf_fig_page import perf_fig_page
from portfolio_tracker.UI.pages.treemap_page import treemap_page
from portfolio_tracker.UI.pages.add_transaction_page import add_transaction
from portfolio_tracker.UI.pages.dividend_page import dividend_page
from portfolio_tracker.UI.pages.import_transactions_page import import_transactions_page

BASE_DIR = Path(__file__).resolve().parent.parent
CACHE_FOLDER = BASE_DIR / "cache"
MAX_AGE = 24 * 60 * 60 # 24 hours

def time_has_to_refresh(saved_time) -> bool:
    """function to check if a refresh of the data is necessary or if
    its fine to use the cache. In this case its fine to use the cache,
    if the last refresh was less than 24 hours ago and 16:00 hasn't
    passed yet"""
    now = time.localtime()
    day = now.tm_mday if now.tm_hour >= 16 else now.tm_mday - 1

    last_16 = time.mktime((now.tm_year, now.tm_mon, day, 16, 0, 0, 0, 0, -1))
    saved_time = time.mktime(saved_time)

    return time.time() - saved_time > MAX_AGE or saved_time <= last_16

def give_insights(transaction_df: pd.DataFrame, pos_dict_sorted: dict, total_buy_price: dict):
    """Gives a dict with all the positions and its profit in percentages"""
    df = pd.DataFrame()
    df['Positions'] = list(pos_dict_sorted.keys())
    df["N stocks"] = [sum(transaction_df["Aantal"][transaction_df["Product"] == pos]) 
                         for pos in df['Positions']]
    df['Profit'] = [pos_dict_sorted[pos] - total_buy_price[pos] for pos in df['Positions']]
    df['Procentual profit'] = [df['Profit'][df['Positions'] == pos].item() / 
                total_buy_price[pos] if total_buy_price[pos] > 0 else 0 
                for pos in df['Positions']]
    df['Procentual profit'] = df['Procentual profit'] * 100
    return df

def make_scrollable(page: QWidget) -> QScrollArea:
    """Wrap a page widget in a vertical scroll area."""
    scroll = QScrollArea()
    scroll.setWidgetResizable(True)
    scroll.setFrameShape(QFrame.NoFrame)
    scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    scroll.setWidget(page)

    bar_width = 14
    scroll.verticalScrollBar().setStyleSheet(f"""
        QScrollBar:vertical {{
            width: {bar_width}px;
            background: #f0f0f0;
            margin: 0px;
        }}
        QScrollBar::handle:vertical {{
            background: #666666;
            min-height: 30px;
            border-radius: {bar_width // 2 - 2}px;
            margin: 2px;
        }}
        QScrollBar::handle:vertical:hover {{
            background: #888888;
        }}
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0px;
        }}
        QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
            background: none;
        }}
    """)
    
    return scroll

class main_window(QMainWindow):
    def __init__(self, transactions_file_path):
        super().__init__()
        self.setWindowTitle("Portfolio Tracker")

        self.change_tracker = False

        initialize_database()

        #Comparing the returned list to empty list
        if os.listdir(CACHE_FOLDER) == []:
            print("No files found in the directory.")
            self.create_data()
            current_time = time.localtime()
            latest_refresh = f"{current_time.tm_mday}-{current_time.tm_mon}, {current_time.tm_hour}:{current_time.tm_min:02d}"
        else:
            print("Some files found in the directory.")
            with open(CACHE_FOLDER / "previous_time.pkl", 'rb') as f:
                time_refresh = pickle.load(f)
            latest_refresh = f"{time_refresh.tm_mday}-{time_refresh.tm_mon}, {time_refresh.tm_hour}:{time_refresh.tm_min:02d}"
            print(latest_refresh)
            if time_has_to_refresh(time_refresh):
                print("Because of time it has to refresh")
                self.create_data()
            else:
                print("No refresh needed")
                self.load_cache_data()
        # self.create_data()

        self.setFixedSize(QSize(800, 800))
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        # Build each "page" as its own widget
        self.home_page = home_page(self.insights, self.overview, self.profits_df)
        self.pie_page = pie_page()
        self.performance_fig_page = perf_fig_page()
        self.treemap_page = treemap_page()
        self.add_transaction_page = add_transaction()
        self.dividend_page = dividend_page(self.dividend_data, self.upcoming_div)
        self.imp_transaction_page = import_transactions_page()

        self.stack.addWidget(make_scrollable(self.home_page)) # index 0
        self.stack.addWidget(self.pie_page) # index 1
        self.stack.addWidget(self.performance_fig_page) # index 2
        self.stack.addWidget(self.dividend_page) # index 3
        self.stack.addWidget(self.treemap_page) # index 4
        self.stack.addWidget(self.imp_transaction_page) #index 5
        self.stack.addWidget(self.add_transaction_page) # index 6

        self.connect_home_buttons()
        self.pie_page.back_btn.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        self.performance_fig_page.back_btn.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        self.dividend_page.back_btn.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        self.treemap_page.back_btn.clicked.connect(lambda: self.stack.setCurrentIndex(0))

        self.imp_transaction_page.back_btn.clicked.connect(lambda: self.go_back_and_set_change())
        self.add_transaction_page.back_btn.clicked.connect(lambda: self.go_back_and_set_change())

        self.home_page.refresh_btn.clicked.connect(
                    lambda: self.go_home_and_reload()
            )
        
        # pages that are rebuilt on reload: attribute name -> (stack index, how to build it)
        self._page_specs = {
            "pie_page":             (1, lambda: pie_page()),
            "performance_fig_page": (2, lambda: perf_fig_page()),
            "dividend_page":        (3, lambda: dividend_page(self.dividend_data, self.upcoming_div)),
            "treemap_page":         (4, lambda: treemap_page()),
        }

    def go_back_and_set_change(self):
        self.stack.setCurrentIndex(0)
        if self.change_tracker == False:
            self.change_tracker = (self.imp_transaction_page.change or 
                                   self.add_transaction_page.change)

    def go_home_and_reload(self):
        self.stack.setCurrentIndex(0)
        if self.change_tracker or False: #if change_tracker wanted remove or False
                        #Thoughts about that, if eneough time has passed, you do want to 
                        # refresh again
            self.change_tracker = False
            self.imp_transaction_page.change = False
            self.add_transaction_page.change = False
            self.reload_all()

    def reload_all(self):
        self.create_data()

        self.replace_home_page()
        self.pie_page = self.replace_page(self.pie_page, pie_page(), 1)
        self.performance_fig_page = self.replace_page(self.performance_fig_page,
                                                       perf_fig_page(), 2)
        self.dividend_page = self.replace_page(self.dividend_page, dividend_page(
            self.dividend_data, self.upcoming_div), 3)
        self.treemap_page = self.replace_page(self.treemap_page, treemap_page(), 4)

    def replace_page(self, old_page, new_page, index):
        self.stack.insertWidget(index, new_page)    # put the new page in the same spot
        self.stack.removeWidget(old_page)           # take the old page out
        old_page.deleteLater()                      # delete the old page
        new_page.back_btn.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        return new_page

    def replace_home_page(self):
        new_page = home_page(self.insights, self.overview, self.profits_df)
        self.stack.insertWidget(0, make_scrollable(new_page))
        self.stack.removeWidget(self.home_page)
        self.home_page.deleteLater()
        self.home_page = new_page
        self.connect_home_buttons()
        self.stack.setCurrentIndex(0) # stay on home page

    def connect_home_buttons(self):
        self.home_page.more_pie_but.clicked.connect(lambda: self.stack.setCurrentIndex(1))
        self.home_page.more_perf_but.clicked.connect(lambda: self.stack.setCurrentIndex(2))
        self.home_page.dividend_but.clicked.connect(lambda: self.stack.setCurrentIndex(3))
        self.home_page.treemap_but.clicked.connect(lambda: self.stack.setCurrentIndex(4))
        self.home_page.import_transactions_but.clicked.connect(lambda: self.stack.setCurrentIndex(5))
        self.home_page.add_transact_but.clicked.connect(lambda: self.stack.setCurrentIndex(6))

    def create_data(self):
        self.df = create_df_from_db()
        all_positions = find_all_positions(self.df)
        self.tickers_dict = give_ticker_dict_positions(all_positions)
        today = find_today()
        tomorrow = find_tommorow()
        ticker_uds_eur = give_ticker_eur_usd()
        usd_eur = decide_usd_eur(ticker_uds_eur)
        self.sorted_pos_dict = give_sorted_pos_dict(self.df, all_positions, start_date = today, end_date = tomorrow, 
                    usd_to_eur = usd_eur)
        self.all_yf_info = get_information_all(self.sorted_pos_dict)

        transaction_per_pos = make_dict_index_tran_per_pos(self.df, all_positions)
        _, total_buy_price = average_order_price(self.df, transaction_per_pos)

        self.insights = give_insights(self.df, self.sorted_pos_dict, total_buy_price)
        self.insights["Current Value"] = [value for value in self.insights["Positions"].map(self.sorted_pos_dict)]
        self.insights = self.insights[self.insights["Current Value"] != 0]
        self.insights = self.insights[["Positions", "N stocks", "Current Value", "Profit", 
                                       "Procentual profit"]]

        self.profit_cur_pos = sum([float(profit) for profit in self.insights["Profit"]])
        self.profits_df = calc_profits_pos_dict(self.df, all_positions)
        self.taken_profits = calc_profit_total(self.profits_df)

        self.insights = self.insights.round(2)
        self.insights = self.insights.sort_values(by=["Current Value"], ascending = False)
        self.insights["Profit_new_format"] = [str(self.insights["Profit"][i]) + " (" + 
                                    str(self.insights["Procentual profit"][i]) + " %)" 
                                    for i in range(len(self.insights))]
        
        self.old_insights = self.insights.copy()
        self.insights = self.insights.drop(columns = ["Profit", "Procentual profit"])
        self.insights = self.insights.rename(columns = {"Profit_new_format": "Profit"})

        # data for performance plots:
        start_date = find_start_date_port(self.df)
        num_dates = find_num_dates(today, start_date)
        all_dates = find_all_dates(num_dates, start_date)
        ticker_currency = give_ticker_eur_usd()
        eurusd_data = find_all_eur_usd(ticker_currency, num_dates, start_date)
        all_values_all_stocks, original_input = portfolio_input_and_value(self.df, all_positions, num_dates, all_dates, eurusd_data, start_date)
        averages = avg_array_axis0(all_values_all_stocks)
        averages_initial = avg_array_axis0(original_input)

        if len(self.df) > 0:
            self.create_plots(averages, averages_initial, start_date, today, all_dates)
        
        self.create_dividend_data(today)
        self.create_overview_dict()

        self.cache_data()

    def create_dividend_data(self, today):
        self.dividend_data = dividends_all_positions(self.df)
        self.total_dividends = calc_total_div(self.dividend_data)
        self.upcoming_div = dividends_coming(self.tickers_dict, today)
        dividend_per_year = dividends_per_year(self.dividend_data)
        div_per_year_plot(dividend_per_year)

    def create_overview_dict(self):
        costs = calc_tranasaction_costs(self.df)
        total_profit = self.profit_cur_pos + self.taken_profits + self.total_dividends + costs
        self.overview = {"Virtual profit/ loss current positions": self.profit_cur_pos, 
                         "Taken profit/ loss": self.taken_profits, 
                         "Received dividend": self.total_dividends, 
                         "Costs": costs,
                         "Total profit/ loss": total_profit}

    def create_plots(self, averages, averages_initial, start_date, today, all_dates):
        create_all_pie_plots(self.sorted_pos_dict, self.all_yf_info)
        create_all_performance_plots(self.df, averages, averages_initial, start_date, today, all_dates)
        create_treemap(self.old_insights)

    def cache_data(self):
        with open(CACHE_FOLDER / "insights.pkl", 'wb') as f:
            pickle.dump(self.insights, f)

        with open(CACHE_FOLDER / "overview.pkl", 'wb') as f:
            pickle.dump(self.overview, f)

        with open(CACHE_FOLDER / "profits_df.pkl", 'wb') as f:
            pickle.dump(self.profits_df, f)

        with open(CACHE_FOLDER / "dividend_data.pkl", 'wb') as f:
            pickle.dump(self.dividend_data, f)

        with open(CACHE_FOLDER / "upcoming_div.pkl", 'wb') as f:
            pickle.dump(self.upcoming_div, f)

        with open(CACHE_FOLDER / "previous_time.pkl", 'wb') as f:
            pickle.dump(time.localtime(), f)

    def load_cache_data(self):
        with open(CACHE_FOLDER / "insights.pkl", 'rb') as f:
            self.insights = pickle.load(f)

        with open(CACHE_FOLDER / "overview.pkl", 'rb') as f:
            self.overview = pickle.load(f)

        with open(CACHE_FOLDER / "profits_df.pkl", 'rb') as f:
            self.profits_df = pickle.load(f)

        with open(CACHE_FOLDER / "dividend_data.pkl", 'rb') as f:
            self.dividend_data = pickle.load(f)

        with open(CACHE_FOLDER / "upcoming_div.pkl", 'rb') as f:
            self.upcoming_div = pickle.load(f)

def run_app(transactions_file_path):
    app = QApplication(sys.argv)
    
    window = main_window(transactions_file_path)
    window.show()

    sys.exit(app.exec())
    