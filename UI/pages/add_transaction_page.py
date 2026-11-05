from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout,
    QPushButton, QLabel, QHBoxLayout,
    QApplication, QTableView, QStackedWidget,
    QTableView, QLineEdit, QDateEdit,
    QComboBox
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
from datetime import datetime
import logging

from portfolio_tracker.database.database import get_connection, initialize_database, load_single_transaction_to_db, check_and_print

logging.disable(logging.CRITICAL)

class add_transaction(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.change = False # Var to keep track if anything changed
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

        self.get_buy_or_sell(style_sheet)
        self.get_stock_name(style_sheet)
        self.get_date()
        self.get_transaction_value(style_sheet)
        self.get_number_of_stocks(style_sheet)
        self.get_transaction_cost(style_sheet)

        self.add_label_and_interaction(self.buy_or_sell, "Buy or Sell:")
        self.add_label_and_interaction(self.user_stock_name, "Stock Name:")
        self.add_label_and_interaction(self.user_transaction_date, "Date of transaction:")
        self.add_label_and_interaction(self.transaction_value, "Value of transaction")
        self.add_label_and_interaction(self.number_of_stocks, "Number of items:")
        self.add_label_and_interaction(self.transaction_cost, "Transaction costs:")

        self.mistake_label = QLabel("")
        self.mistake_label.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        self.transaction_layout.addWidget(self.mistake_label)
        self.input_button = QPushButton("Add Transaction")
        self.transaction_layout.addWidget(self.input_button)

    def get_buy_or_sell(self, style):
        self.buy_or_sell = QComboBox()
        self.buy_or_sell.addItems(["Buy", "Sell"])
        self.buy_or_sell.setCurrentIndex(0)
        
        # Needed to align the shown text
        self.buy_or_sell.setEditable(True)
        # Prevent writing
        self.buy_or_sell.lineEdit().setReadOnly(True)
        self.buy_or_sell.lineEdit().setAlignment(Qt.AlignCenter)

        # Align drop down options
        for i in range(self.buy_or_sell.count()):
            self.buy_or_sell.setItemData(i, Qt.AlignCenter, Qt.TextAlignmentRole)

        # Fix hover
        self.buy_or_sell.setStyleSheet("""
        QComboBox QAbstractItemView {
            background: white;
            color: black;
            outline: 0;
        }
        QComboBox QAbstractItemView::item {
            background: white;
            color: black;
        }
        QComboBox QAbstractItemView::item:selected {
            background: white;
            color: black;
        }
        QComboBox QAbstractItemView::item:hover {
            background: #0e7190;
        }
        """)
    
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

    def get_number_of_stocks(self, style):
        self.number_of_stocks = QLineEdit()
        self.number_of_stocks.setStyleSheet(style)
        self.number_of_stocks.setAlignment(Qt.AlignmentFlag.AlignCenter)

    def get_transaction_cost(self, style):
        self.transaction_cost = QLineEdit()
        self.transaction_cost.setStyleSheet(style)
        self.transaction_cost.setAlignment(Qt.AlignmentFlag.AlignCenter)

    def add_label_and_interaction(self, interaction, label_name: str):
        label = QLabel(label_name)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.transaction_layout.addWidget(label)
        self.transaction_layout.addWidget(interaction)

    def retrieve_data(self):
        buy_or_sell = self.buy_or_sell.currentText()

        stock_name = self.user_stock_name.text()
        stock_name = stock_name.upper()

        transaction_date =  self.user_transaction_date.date()
        transaction_date = transaction_date.toPython().strftime("%d-%m-%Y")
        print(type(transaction_date))

        transaction_value = self.transaction_value.text()
        N_stocks = self.number_of_stocks.text()
        transaction_costs = self.transaction_cost.text()

        print(stock_name, transaction_date, transaction_value)

        #TODO: Set checks to see if input is false, if False print in red a statement
        check_everything_ok = True
        mistakes = []

        #TODO: add check for buy_or_sell, that it is selected
        if buy_or_sell not in ["Buy", "Sell"]:
            print("Wrong format")
            mistakes.append("Buy or Sell option is not filled in.")
            check_everything_ok = False

        if not is_valid_stock_name(stock_name):
            print("Wrong format")
            mistakes.append("stock name")
            check_everything_ok = False

        #Checks (or above already), that dates are reasonable (before tommorow)
        if not is_correct_date(transaction_date):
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

        if not is_number(N_stocks):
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

        if not check_everything_ok:
            self.mistake_label.setText(f"Wrong format in {mistakes}")
            self.mistake_label.setStyleSheet("color: red;")
        else:
            if buy_or_sell == "Buy":
                self.execute_buy(stock_name, transaction_date, N_stocks, transaction_value, 
                    transaction_costs)
            else:
                self.execute_sell(stock_name, transaction_date, N_stocks, transaction_value, 
                    transaction_costs)

    def execute_buy(self, stock_name, transaction_date, N_stocks, transaction_value, 
                    transaction_costs):
        ticker = yf.Ticker(stock_name)
        currency_stock = ticker.info.get("currency")

        #retrieve possible ISIN:
        connection = get_connection()
        isin_retriev = connection.execute("SELECT isin FROM securities WHERE name = ?",
            (stock_name,)
        )

        rows = isin_retriev.fetchone()
        assert len(rows) == 0 or len(rows) == 1

        if len(rows) == 1:
            isin = rows[0]
            connection.close()
        else:
            query = "SELECT COUNT(isin) FROM securities"
            num_securities = connection.execute(query).fetchone()[0]
            isin = str(num_securities + 1)
            connection.close()

        #TODO: Finish
        self.transaction_dict = {"Product": stock_name, "ISIN": isin, 
            "Datum": transaction_date, "Tijd": "nvt",
            "Aantal": str(N_stocks), "Waarde EUR": "-" + str(transaction_value), "Lokale valuta": 
            currency_stock, "Koers_valuta": currency_stock, "Beurs": "nvt", 
            "Uitvoeringsplaats": "nvt", "AutoFX Kosten": 0.0, 
            "Transactiekosten en/of kosten van derden EUR": float(transaction_costs) * -1,
            "Totaal EUR": str(-float(transaction_value) - float(transaction_costs)), "Order ID": 
            "nvt", "security_id": "nvt", "Koers": str(float(transaction_value) / float(N_stocks)), 
            "Wisselkoers": None}

        initialize_database()
        check_load = load_single_transaction_to_db(self.transaction_dict)
        if check_load:
            print("Loading worked")
            check_and_print(self.transaction_dict)
            self.mistake_label.setText("Transaction Uploaded")
            self.mistake_label.setStyleSheet("color: green;")
            self.change = True
        else:
            print("Something went wrong :(")
            self.mistake_label.setText("Something went wrong :(")
            self.mistake_label.setStyleSheet("color: red;")

    def execute_sell(self, stock_name, transaction_date, N_stocks, transaction_value, 
                    transaction_costs):
        ticker = yf.Ticker(stock_name)
        currency_stock = ticker.info.get("currency")

        #retrieve possible ISIN:
        connection = get_connection()
        isin_retriev = connection.execute("SELECT isin FROM securities WHERE name = ?",
            (stock_name,)
        )

        rows = isin_retriev.fetchone()
        assert len(rows) == 0 or len(rows) == 1

        if len(rows) != 1:
            self.mistake_label.setText("Position not in your portfolio, so can't be sold")
            self.mistake_label.setStyleSheet("color: red;")
            print("Position not in your portfolio, so can't be sold")
            connection.close()

        isin = rows[0]
        connection.close()

        # TODO: Add check for num


        print(f"isin = {isin} \nstock_name = {stock_name} \nKoers_valuta = {currency_stock}")

        #TODO: check if the transaction dict is correct with minus and plus
        self.transaction_dict = {"Product": stock_name, "ISIN": isin, 
                    "Datum": transaction_date, "Tijd": "nvt",
                    "Aantal": "-" + str(N_stocks), "Waarde EUR": str(transaction_value), "Lokale valuta": 
                    currency_stock, "Koers_valuta": currency_stock, "Beurs": "nvt", 
                    "Uitvoeringsplaats": "nvt", "AutoFX Kosten": 0.0, 
                    "Transactiekosten en/of kosten van derden EUR": float(transaction_costs) * -1,
                    "Totaal EUR": str(float(transaction_value) - float(transaction_costs)), "Order ID": 
                    "nvt", "security_id": "nvt", "Koers": str(float(transaction_value) / float(N_stocks)), 
                    "Wisselkoers": None}
        
        initialize_database()
        check_load = load_single_transaction_to_db(self.transaction_dict)
        if check_load:
            print("Loading worked")
            check_and_print(self.transaction_dict)
            self.mistake_label.setText("Transaction Uploaded")
            self.mistake_label.setStyleSheet("color: green;")
            self.change = True
            # Go back to homepage?
        else:
            print("Something went wrong :(")
            self.mistake_label.setText("Something went wrong :(")
            self.mistake_label.setStyleSheet("color: red;")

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

def is_correct_date(date: str) -> bool:
    """Check if the date is in day month year format.
    
    >>> is_correct_date("09-10-2026")
    True
    >>> is_correct_date("2026-10-09")
    False
    """
    try:
        datetime.strptime(date, "%d-%m-%Y")
        return True
    except (ValueError, TypeError):
        return False

if __name__ == "__main__":
    import doctest
    doctest.testmod(verbose=True)
