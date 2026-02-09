from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout,
    QPushButton, QLabel, QHBoxLayout
)
from PySide6.QtCore import QSize, Qt
from UI.layout_color import Color
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PySide6.QtGui import QPixmap
from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent

def pie_figure(option: str):
    folder = "pie_figures"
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
    folder = "performance_figures"
    file = option + ".png"
    path = BASE_DIR / folder / file
    pixmap = QPixmap(path)

    if not pixmap:
        print("No figure found")
        return None
    
    return pixmap


class main_window(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Portfolio Tracker")

        self.setFixedSize(QSize(800, 800))
        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QVBoxLayout()
        central.setLayout(main_layout)

        self.info_label = QLabel("Portfolio Overview")
        self.refresh_btn = QPushButton("Refresh Data")

        main_layout.addWidget(self.info_label)
        main_layout.addWidget(self.refresh_btn)

        images_layout = QHBoxLayout()

        perf_plot = QLabel("Performance")
        pixmap_perf = perf_figure("Your portofolio vs S&P 500")
        #print("Pixmap is null:", pixmap_perf is None or pixmap_perf.isNull())
        if pixmap_perf:
            perf_plot.setPixmap(pixmap_perf.scaled(400, 400, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            #perf_plot.setScaledContents(True)
            images_layout.addWidget(perf_plot)
        
        pie_plot = QLabel("Spread")
        pixmap = pie_figure('All')
        #print("Pixmap is null:", pixmap is None or pixmap.isNull())
        if pixmap:
            pie_plot.setPixmap(pixmap.scaled(300, 300, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            #pie_plot.setScaledContents(True)
            images_layout.addWidget(pie_plot)

        main_layout.addLayout(images_layout)
        
        #print(BASE_DIR)
        