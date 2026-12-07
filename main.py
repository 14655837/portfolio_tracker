from portfolio_tracker.portfolio_files.get_portfolio import create_df
from portfolio_tracker.UI.main_window import run_app

import sys
import os

from PySide6.QtWidgets import QApplication, QWidget, QMainWindow, QLabel



def run_portfolio(file_name: str) -> None:
    df = create_df(file_name)
    print(df.head())
    return None

if __name__ == "__main__":
    run_app(r"C:\Users\Mikev\Personal\Nuttig\Beleggen\transactions\Transactions_10-9-26.csv")
        