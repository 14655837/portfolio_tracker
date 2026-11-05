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
import os

from portfolio_tracker.portfolio_files.dividend import dividends_per_year, div_per_year_plot
from portfolio_tracker.UI.pages.pie_page import ImageLabel

BASE_DIR = Path(__file__).resolve().parent.parent.parent

class TableModelDF(QAbstractTableModel):
    def __init__(self, data):
        super().__init__()
        self._data = data

    def data(self, index, role):
        if role == Qt.DisplayRole:
            value = self._data.iloc[index.row(), index.column()]
            return str(value)
        else:
            return None

    def rowCount(self, index):
        return len(self._data)

    def columnCount(self, index):
        return len(self._data.columns)

    def headerData(self, section, orientation, role):
        if role == Qt.ItemDataRole.DisplayRole:
            if orientation == Qt.Orientation.Horizontal:
                return str(self._data.columns[section])
            else:
                return str(self._data.index[section])
        return None

    def set_data(self, data):
        self.beginResetModel()
        self._data = data
        self.endResetModel()

class Table_upcoming_div(QTableView):
    def resizeEvent(self, event):
        super().resizeEvent(event)
        total_width = self.window().width()
        self.setColumnWidth(0, int(0.33 * total_width))
        self.setColumnWidth(1, 0.33 * int(total_width))
        self.setColumnWidth(2, 0.33 * int(total_width))

class dividend_page(QWidget):
    def __init__(self, dividend_info, upcoming_div, parent=None):
        super().__init__(parent)
        self.table_style = ("""
            QTableView {
                background-color: #1e1e2e;
                alternate-background-color: #2a2a3c;
                color: #cdd6f4;
                gridline-color: #45475a;
                font-size: 13px;
                font-family: "Segoe UI";
                selection-background-color: #89b4fa;
                selection-color: #1e1e2e;
                border: 1px solid #45475a;
            }
            QHeaderView::section {
                background-color: #313244;
                color: #cdd6f4;
                padding: 6px;
                border: none;
                font-weight: bold;
            }
            QTableView::item {
                padding: 4px;
            }
        """)

        self.page_layout = QVBoxLayout()
        self.back_btn = QPushButton("<- Back to Home")
        self.page_layout.addWidget(self.back_btn)
        self.div_per_year = dividends_per_year(dividend_info)
        div_per_year_plot(self.div_per_year)
        self.add_div_figure("div_per_year.png")
        self.create_title("Upcoming dividends")
        self.add_upcoming_div(upcoming_div)

        self.setLayout(self.page_layout)

    def show_div_per_year(self):
        pass

    def div_per_position(self):
        pass

    def add_upcoming_div(self, upcoming_div_data):
        self.table = Table_upcoming_div()
        stocks = list(value[0][0] for value in upcoming_div_data.values())
        amount = list(value[0][1] for value in upcoming_div_data.values())
        df_upcoming_div = pd.DataFrame({"Date": list(upcoming_div_data.keys()),
                                       "Stock": stocks,
                                       "Amount": amount})
        self.model = TableModelDF(df_upcoming_div)
        self.table.setModel(self.model)
        self.table.setStyleSheet(self.table_style)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.page_layout.addWidget(self.table)

    def add_div_figure(self, file_name: str):
        self.image_label = ImageLabel()
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        self.div_figure(file_name)
        self.page_layout.addWidget(self.image_label)

    def create_title(self, title_name):
        title = QLabel(title_name)
        font = title.font()
        font.setPointSize(20)
        title.setFont(font)
        title.setAlignment(
            Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop
        )
        self.page_layout.addWidget(title)
    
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
        