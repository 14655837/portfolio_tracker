from PySide6.QtWidgets import (
    QWidget, QVBoxLayout,
    QPushButton
)
from PySide6.QtCore import Qt, QUrl
from PySide6.QtWebEngineWidgets import QWebEngineView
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

        # Add back button
        self.back_btn = QPushButton("<- Back to Home")
        self.treemap_page.addWidget(self.back_btn)

        # Add plot
        self.plot_widget = QWebEngineView()
        self.treemap_figure("treemap")
        self.treemap_page.addWidget(self.plot_widget)
        self.setLayout(self.treemap_page)

    def treemap_figure(self, option: str):
            html = option + ".html"
            folder = "figures/treemap"
            path = BASE_DIR / folder / html
            if os.path.exists(path):
                self.plot_widget.load(QUrl.fromLocalFile(path))
            else:
                self.web_view = QWebEngineView(self)
                self.plot_widget.setHtml("""
                    <!DOCTYPE html>
                    <html>
                    <head>
                        <meta charset="UTF-8">
                        <style>
                            html, body {
                                width: 100%;
                                height: 100%;
                                margin: 0;
                                padding: 0;
                            }

                            body {
                                display: flex;
                                justify-content: center;
                                align-items: center;
                                font-family: Arial, sans-serif;
                                color: gray;
                                font-size: 16px;
                            }
                        </style>
                    </head>
                    <body>
                        <div>No plot available</div>
                    </body>
                    </html>
                """)
                                        