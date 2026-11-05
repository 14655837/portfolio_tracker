from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout,
    QPushButton, QLabel, QHBoxLayout,
    QApplication, QTableView, QStackedWidget,
    QTableView, QHeaderView, QTableWidget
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
from portfolio_tracker.portfolio_files.profits_per_pos import make_dict_index_tran_per_pos, average_order_price
from portfolio_tracker.portfolio_files.time_functions import find_num_dates, find_all_dates, find_start_date_port, find_today, find_tommorow
from portfolio_tracker.portfolio_files.currency import find_all_eur_usd, give_ticker_eur_usd, decide_usd_eur
from portfolio_tracker.portfolio_files.positions import find_all_positions, give_sorted_pos_dict

BASE_DIR = Path(__file__).resolve().parent.parent.parent

def pie_figure(option: str):
    folder = "figures/pie_figures"
    if option == 'All':
        path = BASE_DIR / folder / "pie_plot_all.png"
        pixmap = QPixmap(path)
    elif option == 'Etf vs stock':
        path = BASE_DIR / folder / "Etf_vs_stocks.png"
        pixmap = QPixmap(path)
    elif option == 'strategy':
        path = BASE_DIR / folder / "strategy.png"
        pixmap = QPixmap(path)
    else:
        print("No figure found")
        return None
    return pixmap

def perf_figure(option: str):
    folder = "figures/performance_figures"
    file = option + ".png"
    path = BASE_DIR / folder / file
    pixmap = QPixmap(path)

    if not pixmap:
        print("No figure found")
        return None
    
    return pixmap

class TableModelDF(QAbstractTableModel):
    def __init__(self, data):
        super().__init__()
        self._data = data

    def data(self, index, role):
        if role == Qt.DisplayRole:
            value = self._data.iloc[index.row(), index.column()]
            return str(value)
        if role == Qt.ItemDataRole.ForegroundRole:
            column_name = self._data.columns[index.column()]
            if column_name in ("Profit"):
                value = self._data.iloc[index.row(), index.column()]
                profit, _, _ = value.split(" ")
                profit = float(profit)
                if profit < 0:
                    return QColor("red")
                elif profit > 0:
                    return QColor("green")
                else:
                    return QColor("black")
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

class TableModelDF_profits(QAbstractTableModel):
    def __init__(self, data):
        super().__init__()
        self._data = data

    def data(self, index, role):
        if role == Qt.DisplayRole:
            value = self._data.iloc[index.row(), index.column()]
            return str(value)
        if role == Qt.ItemDataRole.ForegroundRole:
            column_name = self._data.columns[index.column()]
            if column_name in ("Profit", "Profit in %"):
                value = self._data.iloc[index.row(), index.column()]
                #profit, _, _ = value.split(" ")
                profit = float(value)
                if profit < 0:
                    return QColor("red")
                elif profit > 0:
                    return QColor("green")
                else:
                    return QColor("black")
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

class TableModelLists(QAbstractTableModel):
    def __init__(self, data):
        super().__init__()
        self._data = data

    def data(self, index, role):
        if role == Qt.DisplayRole:
            if index.column() == 1:
                return str(self._data[index.row()][1])
            else:
                return self._data[index.row()][index.column()]
            
        if role == Qt.ItemDataRole.ForegroundRole:
            if index.column() == 1:
                raw_value = self._data[index.row()][1]
                if isinstance(raw_value, (float, int)) or (isinstance(raw_value, str) and raw_value.replace('.', '', 1).lstrip('-').isnumeric()):
                    value = float(self._data[index.row()][1])
                    if value < 0:
                        return QColor("red")
                    elif value > 0:
                        return QColor("green")
                    else:
                        return QColor("black")

    def rowCount(self, index):
        return len(self._data)

    def columnCount(self, index):
        return len(self._data[0])

    def headerData(self, section, orientation, role):
        if role == Qt.ItemDataRole.DisplayRole:
            if orientation == Qt.Orientation.Horizontal:
                return ["Performance", "EUR"][section]

        return None

    def set_data(self, data):
        self.beginResetModel()
        self._data = data
        self.endResetModel()

class Table_four_items(QTableView):
    def resizeEvent(self, event):
        super().resizeEvent(event)
        total_width = self.window().width()
        self.setColumnWidth(0, 0.2 * int(total_width))
        self.setColumnWidth(1, 0.2 * int(total_width))
        self.setColumnWidth(2, 0.2 * int(total_width))
        self.setColumnWidth(3, 0.2 * int(total_width))

def fit_table_to_contents(table: QTableView) -> None:
    """Make a QTableView exactly as tall as its contents (no inner scrolling)."""
    table.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    table.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
    table.resizeRowsToContents()

    height = (
        table.horizontalHeader().height()
        + table.verticalHeader().length()
        + 2 * table.frameWidth()
    )
    table.setFixedHeight(height)

class Table_performance(QTableView):
    def resizeEvent(self, event):
        super().resizeEvent(event)
        total_width = self.window().width()
        self.setColumnWidth(0, int(0.75 * total_width))
        self.setColumnWidth(1, 0.25 * int(total_width))

class home_page(QWidget):
    def __init__(self, insight_df, overview: dict, sold_positions: dict, parent=None):
        super().__init__(parent)
        self.insights = insight_df
        page = QWidget()
        self.main_layout = QVBoxLayout(page)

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

        page.setLayout(self.main_layout)

        self.buttons_more_plots_pages()
        self.create_title("Portofolio Overview")
        self.layout2 = QHBoxLayout()
        self.add_figures()
        self.create_performance_overview(overview)
        self.main_layout.addLayout(self.layout2)

        self.create_title("Positions", size = 20)
        self.create_position_overview()
        self.create_title("Sold positions", size = 20)
        self.create_sold_positions(sold_positions)

        self.refresh_btn = QPushButton("Resfresh positions")
        self.main_layout.addWidget(self.refresh_btn)
        self.setLayout(self.main_layout)

    def create_title(self, title_name, size: int = 30):
        title = QLabel(title_name)
        font = title.font()
        font.setPointSize(size)
        title.setFont(font)
        title.setAlignment(
            Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop
        )
        self.main_layout.addWidget(title)

    def create_performance_overview(self, overview):
        overview_list = [[key, round(value, 2)] for key, value in overview.items()]
        
        dict_table = Table_performance()
        dict_model = TableModelLists(overview_list)
        dict_table.verticalHeader().setVisible(False)

        dict_table.setModel(dict_model)
        dict_table.setStyleSheet(self.table_style)
        fit_table_to_contents(dict_table)
        self.layout2.addWidget(dict_table)

    def create_position_overview(self):
        self.table = Table_four_items()
        self.model = TableModelDF(self.insights)
        self.table.setModel(self.model)
        self.table.setStyleSheet(self.table_style)

        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        fit_table_to_contents(self.table)
        self.main_layout.addWidget(self.table)

    def create_sold_positions(self, data: pd.DataFrame):
        data = data.rename(columns={"Partially sold bool": "Is partially sold"})
        data = data.sort_values(by=["Profit"], ascending = False)
        sold_pos_table = Table_four_items()
        self.model = TableModelDF_profits(data)
        sold_pos_table.setModel(self.model)
        sold_pos_table.setStyleSheet(self.table_style)

        sold_pos_table.setAlternatingRowColors(True)
        sold_pos_table.verticalHeader().setVisible(False)
        fit_table_to_contents(sold_pos_table)
        self.main_layout.addWidget(sold_pos_table)

    def add_figures(self):
        images_layout = QHBoxLayout()
        needed_width = 0.5 * self.window().width()

        perf_plot = QLabel("Performance")
        pixmap_perf = perf_figure("Your portofolio vs S&P 500")
        if pixmap_perf:
            perf_plot.setPixmap(pixmap_perf.scaled(needed_width * 2, 
                    needed_width, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            images_layout.addWidget(perf_plot)
        
        pie_plot = QLabel("Spread")
        pixmap = pie_figure('All')
        if pixmap:
            pie_plot.setPixmap(pixmap.scaled(needed_width, needed_width, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            images_layout.addWidget(pie_plot)

        self.main_layout.addLayout(images_layout)

    def buttons_more_plots_pages(self):
        self.more_pie_but = QPushButton("Pie plots")
        self.more_perf_but = QPushButton("Performance")
        self.treemap_but = QPushButton("Treemap")
        self.dividend_but = QPushButton("Dividend")
        self.import_transactions_but = QPushButton("Import")
        self.add_transact_but = QPushButton("Add transaction")
        menu_bar = QWidget()
        menu_bar.setFixedHeight(60)
        
        menu_layout = QHBoxLayout(menu_bar)
        menu_layout.addWidget(self.more_pie_but)
        menu_layout.addWidget(self.more_perf_but)
        menu_layout.addWidget(self.dividend_but)
        menu_layout.addWidget(self.treemap_but)
        menu_layout.addWidget(self.import_transactions_but)
        menu_layout.addWidget(self.add_transact_but)

        menu_bar.setStyleSheet("""
            QWidget {
                background-color: #20242b;
            }

            QPushButton {
                color: white;
                background-color: transparent;
                border: none;
                padding: 10px 20px;
                font-size: 15px;
            }

            QPushButton:hover {
                background-color: #343a43;
            }

            QPushButton:pressed {
                background-color: #4a5260;
            }
        """)
        self.main_layout.addWidget(menu_bar)
        