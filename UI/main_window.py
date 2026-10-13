from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout,
    QPushButton, QLabel, QHBoxLayout,
    QApplication, QTableView, QStackedWidget
)
from PySide6.QtCore import QSize, Qt, QAbstractTableModel
from portfolio_tracker.UI.layout_color import Color
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PySide6.QtGui import QPixmap, QColor
from pathlib import Path
import sys
import os

from portfolio_tracker.portfolio_files.get_portfolio import create_df_from_db
from portfolio_tracker.portfolio_files.profits_per_pos import prepare_insights, give_insights, make_dict_index_tran_per_pos, average_order_price
from portfolio_tracker.portfolio_files.time_functions import find_num_dates, find_all_dates, find_start_date_port, find_today, find_tommorow
from portfolio_tracker.portfolio_files.currency import find_all_eur_usd, give_ticker_eur_usd, decide_usd_eur
from portfolio_tracker.portfolio_files.positions import find_all_positions, give_sorted_pos_dict
from portfolio_tracker.portfolio_files.dividend import dividends_all_positions, calc_total_div
from portfolio_tracker.portfolio_files.taken_profits import calc_profit_total, calc_tranasaction_costs
from portfolio_tracker.portfolio_files.performance_visualization import create_all_performance_plots
from portfolio_tracker.portfolio_files.pie_visualization import create_all_pie_plots

from portfolio_tracker.database.database import get_connection, initialize_database

from portfolio_tracker.UI.pages.home_page import home_page
from portfolio_tracker.UI.pages.pie_page import pie_page
from portfolio_tracker.UI.pages.perf_fig_page import perf_fig_page
from portfolio_tracker.UI.pages.treemap_page import treemap_page
from portfolio_tracker.UI.pages.add_transaction_page import add_transaction
from portfolio_tracker.UI.pages.dividend_page import dividend_page
from portfolio_tracker.UI.pages.import_transactions_page import import_transactions_page

BASE_DIR = Path(__file__).resolve().parent.parent

class main_window(QMainWindow):
    def __init__(self, transactions_file_path):
        super().__init__()
        self.setWindowTitle("Portfolio Tracker")

        #connection = get_connection()
        initialize_database()
        self.df = create_df_from_db()
        self.create_data()

        self.setFixedSize(QSize(800, 800))
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        # Build each "page" as its own widget
        self.home_page = home_page(self.insights, self.overview)
        self.pie_page = pie_page()
        self.performance_fig_page = perf_fig_page()
        self.treemap_page = treemap_page()
        self.add_transaction_page = add_transaction()
        self.dividend_page = dividend_page(self.dividend_data)
        self.imp_transaction_page = import_transactions_page()

        self.stack.addWidget(self.home_page) # index 0
        self.stack.addWidget(self.pie_page) # index 1
        self.stack.addWidget(self.performance_fig_page) # index 2
        self.stack.addWidget(self.dividend_page) # index 3
        self.stack.addWidget(self.treemap_page) # index 4
        self.stack.addWidget(self.imp_transaction_page) #index 5
        self.stack.addWidget(self.add_transaction_page) # index 6

        self.home_page.more_pie_but.clicked.connect(lambda: self.stack.setCurrentIndex(1))
        self.pie_page.back_btn.clicked.connect(lambda: self.stack.setCurrentIndex(0))

        self.home_page.more_perf_but.clicked.connect(lambda: self.stack.setCurrentIndex(2))
        self.performance_fig_page.back_btn.clicked.connect(lambda: self.stack.setCurrentIndex(0))

        self.home_page.dividend_but.clicked.connect(lambda: self.stack.setCurrentIndex(3))
        self.dividend_page.back_btn.clicked.connect(lambda: self.stack.setCurrentIndex(0))

        self.home_page.treemap_but.clicked.connect(lambda: self.stack.setCurrentIndex(4))
        self.treemap_page.back_btn.clicked.connect(lambda: self.stack.setCurrentIndex(0))

        self.home_page.import_transactions_but.clicked.connect(lambda: self.stack.setCurrentIndex(5))
        self.imp_transaction_page.back_btn.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        # Does not refresh the other pages! TODO!
        self.imp_transaction_page.back_btn.clicked.connect(lambda: self.create_data())
        
        self.home_page.add_transact_but.clicked.connect(lambda: self.stack.setCurrentIndex(6))
        self.add_transaction_page.back_btn.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        # Does not refresh the other pages! TODO!
        self.add_transaction_page.back_btn.clicked.connect(lambda: self.create_data())

    def create_data(self):
        all_positions = find_all_positions(self.df)
        today = find_today()
        tomorrow = find_tommorow()
        ticker_uds_eur = give_ticker_eur_usd()
        usd_eur = decide_usd_eur(ticker_uds_eur)
        self.sorted_pos_dict = give_sorted_pos_dict(self.df, all_positions, start_date = today, end_date = tomorrow, usd_to_eur = usd_eur)

        transaction_per_pos = make_dict_index_tran_per_pos(self.df, all_positions)
        _, total_buy_price = average_order_price(self.df, transaction_per_pos)

        self.insights = give_insights(self.sorted_pos_dict, total_buy_price)
        self.insights["Current Value"] = [value for value in self.insights["Positions"].map(self.sorted_pos_dict)]
        self.insights = self.insights[self.insights["Current Value"] != 0]
        self.insights = self.insights[["Positions", "Current Value", "Profit", "Procentual profit"]]

        self.profit_cur_pos = sum([float(profit) for profit in self.insights["Profit"]])
        self.taken_profits = calc_profit_total(self.df, all_positions)

        self.insights = self.insights.round(2)
        self.insights.sort_values(by=["Current Value"])
        self.insights["Profit_new_format"] = [str(self.insights["Profit"][i]) + " (" + 
                                    str(self.insights["Procentual profit"][i]) + " %)" 
                                    for i in range(len(self.insights))]
        
        self.insights = self.insights.drop(columns = ["Profit", "Procentual profit"])
        self.insights = self.insights.rename(columns = {"Profit_new_format": "Profit"})

        if len(self.df) > 0:
            self.create_plots()
        self.create_dividend_data()
        self.create_overview_dict()

    def create_dividend_data(self):
        self.dividend_data = dividends_all_positions(self.df)
        self.total_dividends = calc_total_div(self.dividend_data)

    def create_overview_dict(self):
        costs = calc_tranasaction_costs(self.df)
        total_profit = self.profit_cur_pos + self.taken_profits + self.total_dividends + costs
        self.overview = {"Virtual profit/ loss current positions": self.profit_cur_pos, 
                         "Taken profit/ loss": self.taken_profits, 
                         "Received dividend": self.total_dividends, 
                         "Costs": costs,
                         "Total profit/ loss": total_profit}

    def create_plots(self):
        create_all_pie_plots(self.sorted_pos_dict)
        create_all_performance_plots(self.df)

def run_app(transactions_file_path):
    app = QApplication(sys.argv)
    
    window = main_window(transactions_file_path)
    window.show()

    sys.exit(app.exec())
    