from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout,
    QPushButton, QLabel, QHBoxLayout,
    QApplication, QTableView, QStackedWidget,
    QTableView
)
from PySide6.QtCore import QSize, Qt, QAbstractTableModel
from portfolio_tracker.UI.layout_color import Color
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PySide6.QtGui import QPixmap, QColor
from pathlib import Path
import pandas as pd
import sys
import os

from portfolio_tracker.portfolio_files.get_portfolio import create_df
from portfolio_tracker.portfolio_files.profits_per_pos import prepare_insights, give_insights, make_dict_index_tran_per_pos, average_order_price
from portfolio_tracker.portfolio_files.time_functions import find_num_dates, find_all_dates, find_start_date_port, find_today, find_tommorow
from portfolio_tracker.portfolio_files.currency import find_all_eur_usd, give_ticker_eur_usd, decide_usd_eur
from portfolio_tracker.portfolio_files.positions import find_all_positions, give_sorted_pos_dict
from portfolio_tracker.portfolio_files.dividend import dividends_per_year, div_per_year_plot
from portfolio_tracker.UI.pages.pie_page import ImageLabel

BASE_DIR = Path(__file__).resolve().parent.parent.parent

class dividend_page(QWidget):
    def __init__(self, dividend_info, parent=None):
        super().__init__(parent)
        self.page_layout = QVBoxLayout()
        self.back_btn = QPushButton("<- Back to Home")
        self.page_layout.addWidget(self.back_btn)
        self.div_per_year = dividends_per_year(dividend_info)
        self.add_div_figure("div_per_year.png")

        self.setLayout(self.page_layout)

    def show_div_per_year(self):
        pass

    def div_per_position(self):
        pass

    def add_div_figure(self, file_name: str):
        self.image_label = ImageLabel()
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        self.div_figure(file_name)
        self.page_layout.addWidget(self.image_label)
    
    def div_figure(self, option: str):
        #TODO: Add check so there won't come an error
        png = option
        folder = "figures/dividend_figures"
        path = BASE_DIR / folder / png
        if os.path.exists(path):
            pixmap = QPixmap(path)
            self.image_label.setPixmap(pixmap)
            return pixmap
        else:
            #TODO: ADD ELSE!
            print("Wrong Path!")
            return None
        