from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout,
    QPushButton, QLabel, QHBoxLayout,
    QApplication, QTableView, QStackedWidget,
    QButtonGroup
)
from PySide6.QtCore import QSize, Qt, QAbstractTableModel, QTimer
from portfolio_tracker.UI.layout_color import Color
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PySide6.QtGui import QPixmap, QColor
from pathlib import Path
import sys
import os

from portfolio_tracker.portfolio_files.get_portfolio import create_df
from portfolio_tracker.portfolio_files.profits_per_pos import prepare_insights, give_insights, make_dict_index_tran_per_pos, average_order_price
from portfolio_tracker.portfolio_files.time_functions import find_num_dates, find_all_dates, find_start_date_port, find_today, find_tommorow
from portfolio_tracker.portfolio_files.currency import find_all_eur_usd, give_ticker_eur_usd, decide_usd_eur
from portfolio_tracker.portfolio_files.positions import find_all_positions, give_sorted_pos_dict

BASE_DIR = Path(__file__).resolve().parent.parent.parent    

class ImageLabel(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.original_pixmap = QPixmap()
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)

    def setPixmap(self, pixmap):
        self.original_pixmap = pixmap
        self.update_pixmap()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.update_pixmap()

    def update_pixmap(self):
        if self.original_pixmap.isNull():
            return

        scaled = self.original_pixmap.scaled(
            self.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )

        super().setPixmap(scaled)

class pie_page(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.pie_page = QVBoxLayout()
        self.back_btn = QPushButton("<- Back to Home")
        self.pie_page.addWidget(self.back_btn)
        self.create_buttons()
        self.setLayout(self.pie_page)

    def create_buttons(self):
        button_row = QHBoxLayout()
        self.image_label = ImageLabel()
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        self.pie_page.addWidget(self.image_label)

        self.btn_positions = QPushButton("Positions")
        self.btn_types = QPushButton("Type of investment")
        self.btn_country = QPushButton("Country")
        self.btn_sector = QPushButton("Sector")
        self.btn_industry = QPushButton("Industry")
        self.btn_currency = QPushButton("Currency")

        self.btn_positions.setCheckable(True)
        self.btn_types.setCheckable(True)
        self.btn_country.setCheckable(True)
        self.btn_sector.setCheckable(True)
        self.btn_industry.setCheckable(True)
        self.btn_currency.setCheckable(True)

        self.chart_group = QButtonGroup(self)
        self.chart_group.setExclusive(True)
        self.chart_group.addButton(self.btn_positions)
        self.chart_group.addButton(self.btn_types)
        self.chart_group.addButton(self.btn_country)
        self.chart_group.addButton(self.btn_sector)
        self.chart_group.addButton(self.btn_industry)
        self.chart_group.addButton(self.btn_currency)

        button_row.addWidget(self.btn_positions)
        button_row.addWidget(self.btn_types)
        button_row.addWidget(self.btn_country)
        button_row.addWidget(self.btn_sector)
        button_row.addWidget(self.btn_industry)
        button_row.addWidget(self.btn_currency)

        self.pie_page.addLayout(button_row)

        self.btn_positions.clicked.connect(lambda: self.pie_figure("pie_plot_all"))
        self.btn_types.clicked.connect(lambda: self.pie_figure("pie_plot_type"))
        self.btn_country.clicked.connect(lambda: self.pie_figure("pie_plot_country"))
        self.btn_sector.clicked.connect(lambda: self.pie_figure("pie_plot_sectors"))
        self.btn_industry.clicked.connect(lambda: self.pie_figure("pie_plot_industry"))
        self.btn_currency.clicked.connect(lambda: self.pie_figure("pie_plot_currency"))

        self.btn_positions.click()

    def pie_figure(self, option: str):
        #TODO: Add check so there won't come an error
        png = option + ".png"
        folder = "figures/pie_figures"
        path = BASE_DIR / folder / png
        if os.path.exists(path):
            pixmap = QPixmap(path)
            self.image_label.setPixmap(pixmap)
            return pixmap
        else:
            #TODO: ADD ELSE!
            return
        