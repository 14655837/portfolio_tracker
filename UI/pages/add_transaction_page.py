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
from portfolio_tracker.portfolio_files.currency import find_all_eur_usd, give_ticker_eur_usd, decide_usd_eur
from portfolio_tracker.portfolio_files.positions import find_all_positions, give_sorted_pos_dict

logging.disable(logging.CRITICAL)

# relevant and big currencies list created by AI
CURRENCIES = [
    "USD",  # US Dollar
    "EUR",  # Euro
    "JPY",  # Japanese Yen
    "GBP",  # British Pound
    "CHF",  # Swiss Franc
    "CAD",  # Canadian Dollar
    "AUD",  # Australian Dollar
    "NZD",  # New Zealand Dollar
    "CNY",  # Chinese Yuan
    "HKD",  # Hong Kong Dollar
    "SGD",  # Singapore Dollar
    "KRW",  # South Korean Won
    "INR",  # Indian Rupee
    "SEK",  # Swedish Krona
    "NOK",  # Norwegian Krone
    "DKK",  # Danish Krone
    "PLN",  # Polish Zloty
    "CZK",  # Czech Koruna
    "HUF",  # Hungarian Forint
    "RON",  # Romanian Leu
    "TRY",  # Turkish Lira
    "BRL",  # Brazilian Real
    "MXN",  # Mexican Peso
    "ZAR",  # South African Rand
    "AED",  # UAE Dirham
    "SAR",  # Saudi Riyal
    "ILS",  # Israeli Shekel
    "TWD",  # Taiwan Dollar
    "THB",  # Thai Baht
]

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

        self.get_stock_name(style_sheet)
        self.get_date()
        self.get_transaction_value(style_sheet)
        self.get_currency(style_sheet)
        self.get_number_of_stocks(style_sheet)
        self.get_transaction_cost(style_sheet)

        self.add_label_and_inteaction(self.user_stock_name, "Stock Name:")
        self.add_label_and_inteaction(self.user_transaction_date, "Date of transaction:")
        self.add_label_and_inteaction(self.transaction_value, "Value of transaction")
        self.add_label_and_inteaction(self.currency, "Currency of the transaction: ")
        self.add_label_and_inteaction(self.number_of_stocks, "Number of item bought:")
        self.add_label_and_inteaction(self.transaction_cost, "Transaction costs:")

        self.mistake_label = QLabel("")
        self.mistake_label.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        self.transaction_layout.addWidget(self.mistake_label)
        self.input_button = QPushButton("Add Transaction")
        self.transaction_layout.addWidget(self.input_button)

    def get_stock_name(self, style):
        self.user_stock_name = QLineEdit()
        self.user_stock_name.setStyleSheet(style)
        self.user_stock_name.setAlignment(Qt.AlignmentFlag.AlignCenter)

    def get_date(self):
        self.user_transaction_date = QDateEdit()
        self.user_transaction_date.setCalendarPopup(True)
        self.user_transaction_date.setDate(QDate.currentDate())    # set to today
        self.user_transaction_date.setDisplayFormat("dd-MM-yyyy")
        self.user_transaction_date.setMinimumDate(QDate(1900, 1, 1))
        self.user_transaction_date.setMaximumDate(QDate.currentDate())
        self.user_transaction_date.setAlignment(Qt.AlignmentFlag.AlignCenter)

    def get_transaction_value(self, style):
        self.transaction_value = QLineEdit()
        self.transaction_value.setStyleSheet(style)
        self.transaction_value.setAlignment(Qt.AlignmentFlag.AlignCenter)

    def get_currency(self, style):
        self.currency = QLineEdit()
        self.currency.setStyleSheet(style)
        self.currency.setAlignment(Qt.AlignmentFlag.AlignCenter)

    def get_number_of_stocks(self, style):
        self.number_of_stocks = QLineEdit()
        self.number_of_stocks.setStyleSheet(style)
        self.number_of_stocks.setAlignment(Qt.AlignmentFlag.AlignCenter)

    def get_transaction_cost(self, style):
        self.transaction_cost = QLineEdit()
        self.transaction_cost.setStyleSheet(style)
        self.transaction_cost.setAlignment(Qt.AlignmentFlag.AlignCenter)

    def add_label_and_inteaction(self, interaction, label_name: str):
        label = QLabel(label_name)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.transaction_layout.addWidget(label)
        self.transaction_layout.addWidget(interaction)

    def retrieve_data(self):
        stock_name = self.user_stock_name.text()
        transaction_date =  self.user_transaction_date.date()
        transaction_date = transaction_date.toPython() 
        transaction_value = self.transaction_value.text()
        N_stocks = self.number_of_stocks.text()
        transaction_costs = self.transaction_cost.text()

        # Currency is set to upper to be constant with the format
        # of the csv transaction files
        currency = self.currency.text().upper()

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

        if not is_integer(N_stocks):
            print("Wrong format")
            mistakes.append("Number of stocks")
            check_everything_ok = False
        else:
            print("Correct format")

        if not is_number(transaction_costs):
            print("Wrong format")
            mistakes.append("Transaction costs")
            check_everything_ok = False
        else:
            print("Correct format")

        if not is_correct_currency(currency):
            print("Wrong format")
            mistakes.append("Currency")
            check_everything_ok = False
        else:
            print("Correct format")

        if not check_everything_ok:
            self.mistake_label.setText(f"Wrong format in {mistakes}")
            self.mistake_label.setStyleSheet("color: red;")
        else:
            #This else statement is only for testing, otherwise this
            # text won't be seen
            self.mistake_label.setText("")
            self.mistake_label.setStyleSheet("color: black;")

def is_number(input: str) -> bool:
    """Check if the number in the string is in actuality a 
    number.
    
    >>> is_number("800")
    True
    >>> is_number("800.11")
    True
    >>> is_number("number")
    False
    >>> is_number("800l")
    False
    """
    try:
        float(input)
        return True
    except ValueError:
        return False

def is_integer(input: str) -> bool:
    """Check if the number in the string is a int
    
    >>> is_integer("8")
    True
    >>> is_integer("8.11")
    False
    >>> is_integer("8l")
    False
    >>> is_integer("number")
    False
    """
    try:
        int(input)
        return True
    except ValueError:
        return False

def is_valid_stock_name(stock_name: str) -> bool:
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

def is_correct_currency(currency: str) -> bool:
    """Checks if the input of currency is a real and correct currency
    
    >>> is_correct_currency("EUR")
    True
    >>> is_correct_currency("EUR1")
    False
    >>> is_correct_currency("USD")
    True
    >>> is_correct_currency("GBP")
    True
    >>> is_correct_currency("GDP")
    False
    """
    if currency in CURRENCIES:
        return True
    else:
        return False