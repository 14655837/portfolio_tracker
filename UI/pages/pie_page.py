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
from portfolio_tracker.portfolio_files.currency import find_all_eur_usd, give_ticker_eur_used, decide_usd_eur
from portfolio_tracker.portfolio_files.positions import find_all_positions, give_sorted_pos_dict

BASE_DIR = Path(__file__).resolve().parent.parent.parent    

from PySide6.QtWidgets import QLabel
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap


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
        #self.btn_positions.click()

    def create_buttons(self):
        button_row = QHBoxLayout()
        self.image_label = ImageLabel()
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        self.pie_page.addWidget(self.image_label)

        self.btn_positions = QPushButton("Positions")
        self.btn_types = QPushButton("Type of investment")
        #self.btn_strategy = QPushButton("Strategy")
        # self.btn_four = QPushButton("Region")
        # self.btn_five = QPushButton("Country")

        self.btn_positions.setCheckable(True)
        self.btn_types.setCheckable(True)
        #self.btn_strategy.setCheckable(True)
        # self.btn_four.setCheckable(True)
        # self.btn_five.setCheckable(True)

        self.chart_group = QButtonGroup(self)
        self.chart_group.setExclusive(True)
        self.chart_group.addButton(self.btn_positions)
        self.chart_group.addButton(self.btn_types)

        button_row.addWidget(self.btn_positions)
        button_row.addWidget(self.btn_types)
        # button_row.addWidget(self.btn_strategy)
        # button_row.addWidget(self.btn_four)
        # button_row.addWidget(self.btn_five)

        # self.btn_positions.setChecked(True)

        self.pie_page.addLayout(button_row)

        self.btn_positions.clicked.connect(lambda: self.pie_figure("Positions"))
        self.btn_types.clicked.connect(lambda: self.pie_figure("Type of investment"))
        #self.btn_strategy.clicked.connect(lambda: self.pie_figure("Strategy"))
        # self.btn_one.clicked.connect(lambda: pie_figure("Positions"))
        # self.btn_one.clicked.connect(lambda: pie_figure("Positions"))

    def pie_figure(self, option: str):
        folder = "pie_figures"
        if option == 'Positions':
            path = BASE_DIR / folder / "pie_plot_all.png"
        elif option == 'Type of investment':
            path = BASE_DIR / folder / "stock_vs_etf.png"
        elif option == 'Strategy':
            path = BASE_DIR / folder / "strategy.png"
        else:
            print("No figure found")
            return None

        pixmap = QPixmap(path)
        self.image_label.setPixmap(pixmap)
        #.scaled(self.image_label.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        return pixmap