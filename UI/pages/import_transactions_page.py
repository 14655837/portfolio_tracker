from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout,
    QPushButton, QLabel, QHBoxLayout,
    QApplication, QTableView, QStackedWidget,
    QTableView, QApplication, QFileDialog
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

from portfolio_tracker.database.database import get_connection, initialize_database, load_csv_in_db

class import_transactions_page(QWidget):
    def __init__(self, parent = None):
        super().__init__(parent)
        self.import_t_page = QVBoxLayout()
        self.back_btn = QPushButton("<- Back to Home")
        self.import_t_page.addWidget(self.back_btn)
        self.button = QPushButton("Choose CSV file")
        self.label = QLabel("No file selected")

        self.button.clicked.connect(self.select_csv_file)

        self.import_t_page.addWidget(self.button)
        self.import_t_page.addWidget(self.label)
        self.setLayout(self.import_t_page)

    def select_csv_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            None,
            "Select CSV file",
            "",
            "CSV Files (*.csv)"
        )

        if file_path:
            print("Selected file:", file_path)