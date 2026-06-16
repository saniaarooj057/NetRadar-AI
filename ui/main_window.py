"""
ui/main_window.py — Sidebar + page switcher (PyQt6)
"""

import os
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QStackedWidget, QLabel, QFrame
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtWidgets import QGraphicsColorizeEffect
from PyQt6.QtGui import QIcon, QColor

from ui.pages.dashboard    import DashboardPage
from ui.pages.sensor       import SensorPage
from ui.pages.research_lab import ResearchLabPage
from ui.pages.reports      import ReportsPage
from ui.pages.settings     import SettingsPage
from backend.sniffer       import SnifferThread, MLModel
from backend.database      import DatabaseManager

ICONS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "icons")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("NetRadar AI Command Center")
        self.setMinimumSize(1200, 800)
        self.setStyleSheet("background-color: #06060E; color: #FFFFFF; font-family: 'Segoe UI';")

        self.model   = MLModel()
        self.db      = DatabaseManager()
        self.db.start_session()   # start session immediately on app launch
        self.sniffer = SnifferThread(self.model, db=self.db)
        self.sniffer.set_interface("Wi-Fi")   # Wi-Fi interface set

        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._build_sidebar())

        self.stack = QStackedWidget()
        root.addWidget(self.stack)

        # Pages
        self.dashboard_page    = DashboardPage(self.sniffer, db=self.db)
        self.sensor_page       = SensorPage(self.sniffer)
        self.research_lab_page = ResearchLabPage(self.model)
        self.reports_page      = ReportsPage(self.db)
        self.settings_page     = SettingsPage(self.model, self.sniffer)

        for page in [
            self.dashboard_page,
            self.sensor_page,
            self.research_lab_page,
            self.reports_page,
            self.settings_page,
        ]:
            self.stack.addWidget(page)

        self._switch_page(0)

    def _build_sidebar(self):
        sidebar = QFrame()
        sidebar.setFixedWidth(80)
        sidebar.setStyleSheet("background-color: #0B0B14; border-right: 1px solid #1A1A2E;")

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(12, 30, 12, 30)
        layout.setSpacing(20)

        # Logo
        logo = QPushButton()
        logo.setFixedSize(62, 62)
        logo.setIcon(QIcon(os.path.join(ICONS_DIR, "logo.svg")))
        logo.setIconSize(QSize(56, 56))
        logo.setStyleSheet("background-color: transparent; border: none;")
        layout.addWidget(logo, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addSpacing(20)

        nav_items = [
            ("layout-dashboard.svg", "Dashboard",   0),
            ("radio.svg",            "Live Sensor",  1),
            ("flask-conical.svg",    "Research Lab", 2),
            ("file-text.svg",        "Reports",      3),
            ("settings.svg",         "Settings",     4),
        ]

        self.nav_buttons = []
        for svg, tip, idx in nav_items:
            btn = QPushButton()
            btn.setFixedSize(52, 52)
            btn.setToolTip(tip)
            btn.setIcon(QIcon(os.path.join(ICONS_DIR, svg)))
            btn.setIconSize(QSize(24, 24))
            btn.clicked.connect(lambda _, i=idx: self._switch_page(i))
            btn.setStyleSheet("border: 1px solid #1E1E2E; border-radius: 12px; background: transparent;")
            layout.addWidget(btn, alignment=Qt.AlignmentFlag.AlignCenter)
            self.nav_buttons.append(btn)

        layout.addStretch()
        return sidebar

    def _switch_page(self, index: int):
        self.stack.setCurrentIndex(index)
        for i, btn in enumerate(self.nav_buttons):
            eff = QGraphicsColorizeEffect()
            if i == index:
                eff.setColor(QColor("#A855F7"))
                btn.setStyleSheet("border: 2px solid #A855F7; border-radius: 12px; background: transparent;")
            else:
                eff.setColor(QColor("#4B5563"))
                btn.setStyleSheet("border: 1px solid #1E1E2E; border-radius: 12px; background: transparent;")
            btn.setGraphicsEffect(eff)


    def closeEvent(self, event):
        self.sniffer.stop()
        self.sniffer.wait(2000)
        self.db.end_session()
        self.db.close()
        super().closeEvent(event)