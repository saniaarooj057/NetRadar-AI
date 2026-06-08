import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from ui.main_window import MainWindow

if __name__ == "__main__":
    QApplication.setAttribute(Qt.ApplicationAttribute.AA_EnableHighDpiScaling if hasattr(Qt.ApplicationAttribute, 'AA_EnableHighDpiScaling') else Qt.ApplicationAttribute.AA_Use96Dpi)
    app = QApplication(sys.argv)
    app.setStyleSheet("QToolTip { color: #ffffff; background-color: #1e1a2e; border: 1px solid #9b59b6; }")
    window = MainWindow()
    window.showMaximized()
    sys.exit(app.exec())