from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout,
    QPushButton, QLabel, QHBoxLayout,
    QApplication, QTableView, QStackedWidget,
    QTableView, QLineEdit, QDateEdit
)
from PySide6.QtCore import QSize, Qt, QAbstractTableModel, QDate
from portfolio_tracker.UI.layout_color import Color
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PySide6.QtGui import QPixmap, QColor
from pathlib import Path
import pandas as pd
import yfinance as yf
import sys
import os
import datetime
import logging

from portfolio_tracker.portfolio_files.get_portfolio import create_df
from portfolio_tracker.portfolio_files.profits_per_pos import prepare_insights, give_insights, make_dict_index_tran_per_pos, average_order_price
from portfolio_tracker.portfolio_files.time_functions import find_num_dates, find_all_dates, find_start_date_port, find_today, find_tommorow
from portfolio_tracker.portfolio_files.currency import find_all_eur_usd, give_ticker_eur_used, decide_usd_eur
from portfolio_tracker.portfolio_files.positions import find_all_positions, give_sorted_pos_dict

logging.disable(logging.CRITICAL)

class add_transaction(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.transaction_layout = QVBoxLayout()
        self.back_btn = QPushButton("<- Back to Home")
        self.transaction_layout.addWidget(self.back_btn)
        self.get_transaction()
        self.input_button.clicked.connect(lambda: self.retrieve_data())
        self.setLayout(self.transaction_layout)

    def get_transaction(self):
        style_sheet = ("""
        *{
            color: 'black'
        }
        *:hover{
            background: '#0e7190'
        }
            
        """)

        self.user_stock_name = QLineEdit()
        self.user_stock_name.setStyleSheet(style_sheet)
        self.user_stock_name.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.user_transaction_date = QDateEdit()
        self.user_transaction_date.setCalendarPopup(True)
        self.user_transaction_date.setDate(QDate.currentDate())    # set to today
        self.user_transaction_date.setDisplayFormat("dd-MM-yyyy")
        self.user_transaction_date.setMinimumDate(QDate(1900, 1, 1))
        self.user_transaction_date.setMaximumDate(QDate.currentDate())
        self.user_transaction_date.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.transaction_value = QLineEdit()
        self.transaction_value.setStyleSheet(style_sheet)
        self.transaction_value.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.transaction_layout.addWidget(self.user_stock_name)
        self.transaction_layout.addWidget(self.user_transaction_date)
        self.transaction_layout.addWidget(self.transaction_value)

        self.input_button = QPushButton("Input the given written texts")
        self.transaction_layout.addWidget(self.input_button)

    def retrieve_data(self):
        stock_name = self.user_stock_name.text()
        transaction_date =  self.user_transaction_date.date()          # returns a QDate object
        transaction_date = transaction_date.toPython() 
        transaction_value = self.transaction_value.text()

        print(stock_name, transaction_date, transaction_value)

        #TODO: Set checks to see if input is false, if False print in red a statement
        check_everything_ok = True
        mistakes = []
        #check stock_name as format so it can work in the portfolio tracker:
        # Currently a place holder
        if not is_valid_stock_name(stock_name):
            print("Wrong format")
            mistakes.append("stock name")
            check_everything_ok = False


        #Checks (or above already), that dates are reasonable (before tommorow)
        if type(transaction_date) != datetime.date:
            print("Wrong format")
            mistakes.append("transaction date")
            check_everything_ok = False

        #check transaction_value
        if not is_number(transaction_value):
            print("Wrong format")
            mistakes.append("transaction value")
            check_everything_ok = False
        else:
            print("Correct format")

        if not check_everything_ok:
            mistake = QLabel(f"Wrong format in {mistakes}")
            self.transaction_layout.addWidget(mistake)

def is_number(input: str):
    """Check if the number in the string is a number.
    
    >>> is_number("800")
    True
    >>> is_number("800.11")
    True
    >>> is_number("800l")
    False
    """
    try:
        float(input)
        return True
    except ValueError:
        return False

def is_valid_stock_name(stock_name: str):
    """Checks if the stock_name is a abbrevation of a stock that
    can be given as input in yfinance library functions.
    
    >>> is_valid_stock_name("HEIA.AS")
    True
    >>> is_valid_stock_name("Heineken")
    False
    >>> is_valid_stock_name("AMZN")
    True
    >>> is_valid_stock_name("stock name")
    False
    """
    try:
        return not yf.Ticker(stock_name).history("1d").empty
    except ValueError:
        return False
