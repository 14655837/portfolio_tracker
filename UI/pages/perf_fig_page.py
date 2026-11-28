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

from portfolio_tracker.UI.pages.pie_page import ImageLabel

BASE_DIR = Path(__file__).resolve().parent.parent.parent    

class perf_fig_page(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.performance_fig_page = QVBoxLayout()
        self.back_btn = QPushButton("<- Back to Home")
        self.performance_fig_page.addWidget(self.back_btn)
        self.create_buttons()
        self.setLayout(self.performance_fig_page)

    def create_buttons(self):
        button_row = QHBoxLayout()
        self.image_label = ImageLabel()
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        self.performance_fig_page.addWidget(self.image_label)

        self.value_vs_initial = QPushButton("Value vs initial")
        self.btn_performance = QPushButton("Performance")
        self.btn_SandP500 = QPushButton("Performance vs S&P 500")
        self.btn_all_world = QPushButton("Performance vs All World")
        self.btn_AEX = QPushButton("Performance vs AEX")

        self.value_vs_initial.setCheckable(True)
        self.btn_performance.setCheckable(True)
        self.btn_SandP500.setCheckable(True)
        self.btn_all_world.setCheckable(True)
        self.btn_AEX.setCheckable(True)

        self.chart_group = QButtonGroup(self)
        self.chart_group.setExclusive(True)
        self.chart_group.addButton(self.value_vs_initial)
        self.chart_group.addButton(self.btn_performance)
        self.chart_group.addButton(self.btn_SandP500)
        self.chart_group.addButton(self.btn_all_world)
        self.chart_group.addButton(self.btn_AEX)

        button_row.addWidget(self.value_vs_initial)
        button_row.addWidget(self.btn_performance)
        button_row.addWidget(self.btn_SandP500)
        button_row.addWidget(self.btn_all_world)
        button_row.addWidget(self.btn_AEX)

        self.performance_fig_page.addLayout(button_row)

        self.value_vs_initial.clicked.connect(lambda: self.pie_figure("Value vs invested capital"))
        self.btn_performance.clicked.connect(lambda: self.pie_figure("Performance of your portfolio in %"))
        self.btn_SandP500.clicked.connect(lambda: self.pie_figure("Your portofolio vs S&P 500"))
        self.btn_all_world.clicked.connect(lambda: self.pie_figure("Your portofolio vs All World"))
        self.btn_AEX.clicked.connect(lambda: self.pie_figure("Your portofolio vs AEX"))

        button_row_time = QHBoxLayout()
        self.chart_group_time = QButtonGroup(self)

        self.all_time_btn = QPushButton("All")
        self.five_year_btn = QPushButton("Five years")
        self.one_year_btn = QPushButton("One Year")
        self.year_to_date_btn = QPushButton("YTD")
        self.three_months_btn = QPushButton("3 months")
        self.one_month_btn = QPushButton("1 month")

        self.all_time_btn.setCheckable(True)
        self.five_year_btn.setCheckable(True)
        self.one_year_btn.setCheckable(True)
        self.year_to_date_btn.setCheckable(True)
        self.three_months_btn.setCheckable(True)
        self.one_month_btn.setCheckable(True)

        self.chart_group_time.setExclusive(True)
        self.chart_group_time.addButton(self.all_time_btn)
        self.chart_group_time.addButton(self.five_year_btn)
        self.chart_group_time.addButton(self.one_year_btn)
        self.chart_group_time.addButton(self.year_to_date_btn)
        self.chart_group_time.addButton(self.three_months_btn)
        self.chart_group_time.addButton(self.one_month_btn)

        button_row_time.addWidget(self.all_time_btn)
        button_row_time.addWidget(self.five_year_btn)
        button_row_time.addWidget(self.one_year_btn)
        button_row_time.addWidget(self.year_to_date_btn)
        button_row_time.addWidget(self.three_months_btn)
        button_row_time.addWidget(self.one_month_btn)

        self.performance_fig_page.addLayout(button_row_time)

        self.all_time_btn.clicked.connect(lambda: self.change_pie_plot_time("All"))
        self.five_year_btn.clicked.connect(lambda: self.change_pie_plot_time(" 5 year"))
        self.one_year_btn.clicked.connect(lambda: self.change_pie_plot_time(" 1 year"))
        self.year_to_date_btn.clicked.connect(lambda: self.change_pie_plot_time(" ytd"))
        self.three_months_btn.clicked.connect(lambda: self.change_pie_plot_time(" 3 months"))
        self.one_month_btn.clicked.connect(lambda: self.change_pie_plot_time(" 1 month"))

        self.btn_SandP500.click()
        self.all_time_btn.click()

    def pie_figure(self, option: str):
        #TODO: Add check so there won't come an error
        self.current_option = option
        png = option + ".png"
        folder = "figures/performance_figures"
        path = BASE_DIR / folder / png
        if os.path.exists(path):
            pixmap = QPixmap(path)
            self.image_label.setPixmap(pixmap)
            self.all_time_btn.click()
            return pixmap
        else:
            print("Path does not exist")
            #TODO: ADD ELSE!
            return

    def change_pie_plot_time(self, time: str):
        if time == "All":
            return
        png = self.current_option + time + ".png"
        folder = "figures/performance_figures"
        path = BASE_DIR / folder / png
        if os.path.exists(path):
            pixmap = QPixmap(path)
            self.image_label.setPixmap(pixmap)
            return pixmap
        else:
            print(f"Path {path} does not exist")
            #TODO: ADD ELSE!
            return
        