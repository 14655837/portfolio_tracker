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
        self.change = False # Var to keep track if anything is imported
        self.import_t_page = QVBoxLayout()
        self.back_btn = QPushButton("<- Back to Home")
        self.import_t_page.addWidget(self.back_btn)

        self.select_csv_btn = QPushButton("Select CSV file")
        self.file_lable = QLabel("No file selected")
        self.file_lable.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        self.upload_btn = QPushButton("Upload selected csv file")

        self.select_csv_btn.clicked.connect(self.select_csv_file)
        self.upload_btn.clicked.connect(self.import_selected_file)

        self.import_t_page.addWidget(self.select_csv_btn)
        self.import_t_page.addWidget(self.file_lable)
        self.import_t_page.addWidget(self.upload_btn)

        self.setLayout(self.import_t_page)

    def select_csv_file(self):
        self.file_path, _ = QFileDialog.getOpenFileName(
            None,
            "Select CSV file",
            "",
            "CSV Files (*.csv)"
        )

        if self.file_path:
            self.file_lable.setText(self.file_path)
            self.file_lable.setStyleSheet("color: black;")
        else:
            self.file_lable.setText("Wrong type of file, should be a csv file.")
            self.file_lable.setStyleSheet("color: red;")

    def import_selected_file(self):
        if self.file_path:
            initialize_database()
            check_load = load_csv_in_db(self.file_path)
            if check_load:
                self.file_lable.setText("file uploaded")
                self.file_lable.setStyleSheet("color: green;")
                self.change = True
            else:
                self.file_lable.setText("The file does not contain the correct columns!")
                self.file_lable.setStyleSheet("color: red;")
        else:
            # TODO: ADD good error handling in this function!
            self.file_lable.setText("First select a correct csv file!")
            self.file_lable.setStyleSheet("color: red;")
            