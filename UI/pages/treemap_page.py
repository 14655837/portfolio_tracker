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

class treemap_page(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.treemap_page = QVBoxLayout()
        self.back_btn = QPushButton("<- Back to Home")
        self.treemap_page.addWidget(self.back_btn)
        self.treemap_figure("treemap")
        self.setLayout(self.treemap_page)

    def treemap_figure(self, option: str):
            #TODO: Add check so there won't come an error
            self.image_label = ImageLabel()
            self.image_label.setAlignment(Qt.AlignmentFlag.AlignHCenter)
            self.treemap_page.addWidget(self.image_label)
            png = option + ".png"
            folder = "figures/treemap"
            path = BASE_DIR / folder / png
            if os.path.exists(path):
                pixmap = QPixmap(path)
                self.image_label.setPixmap(pixmap)
                return pixmap
            else:
                #TODO: ADD ELSE!
                return
            