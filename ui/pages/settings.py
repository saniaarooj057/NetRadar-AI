"""
ui/pages/settings.py — Settings page (PyQt6)
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QPushButton, QLineEdit, QFileDialog, QMessageBox, QComboBox
)
from PyQt6.QtCore import Qt


class SettingsPage(QWidget):
    def __init__(self, model, sniffer, parent=None):
        super().__init__(parent)
        self.model   = model
        self.sniffer = sniffer
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 30, 40, 30)
        layout.setSpacing(20)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        layout.addWidget(QLabel("⚙  Settings",
            styleSheet="color:white; font-size:22px; font-weight:bold;"))

        # Model loader card
        card = QFrame()
        card.setStyleSheet("QFrame { background:#0B0B14; border:1px solid #1E1E2E; border-radius:12px; }")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(20, 16, 20, 16)
        cl.setSpacing(12)
        cl.addWidget(QLabel("Model Configuration",
            styleSheet="color:white; font-size:14px; font-weight:bold; border:none;"))

        row = QHBoxLayout()
        self.model_path = QLineEdit()
        self.model_path.setPlaceholderText("Path to trained model (.pkl / .joblib)")
        self.model_path.setStyleSheet("""
            QLineEdit { background:#1a1a2e; color:#ccccdd;
                border:1px solid #2e2e4e; border-radius:6px;
                padding:8px 12px; font-size:12px; }
        """)
        browse = QPushButton("Browse")
        browse.setStyleSheet(
            "background:#5B21B6; color:white; border:none; border-radius:6px;"
            "padding:8px 20px; font-weight:bold; font-size:12px;")
        browse.clicked.connect(self._browse)
        load = QPushButton("Load Model")
        load.setStyleSheet(
            "background:#059669; color:white; border:none; border-radius:6px;"
            "padding:8px 20px; font-weight:bold; font-size:12px;")
        load.clicked.connect(self._load)
        row.addWidget(self.model_path)
        row.addWidget(browse)
        row.addWidget(load)
        cl.addLayout(row)

        type_row = QHBoxLayout()
        type_row.addWidget(QLabel("Model Type:", styleSheet="color:#94A3B8; border:none;"))
        self.model_type = QComboBox()
        self.model_type.addItems([
            "ML-Ensemble (RF + GB + NN)",
            "GAN Discriminator",
            "Random Forest Only",
            "Neural Network Only",
        ])
        self.model_type.setStyleSheet("""
            QComboBox { background:#1a1a2e; color:#ccccdd;
                border:1px solid #2e2e4e; border-radius:6px;
                padding:7px 12px; font-size:12px; }
        """)
        type_row.addWidget(self.model_type)
        type_row.addStretch()
        cl.addLayout(type_row)
        layout.addWidget(card)

        # Network interface card
        card2 = QFrame()
        card2.setStyleSheet("QFrame { background:#0B0B14; border:1px solid #1E1E2E; border-radius:12px; }")
        c2l = QVBoxLayout(card2)
        c2l.setContentsMargins(20, 16, 20, 16)
        c2l.setSpacing(12)
        c2l.addWidget(QLabel("Network Interface",
            styleSheet="color:white; font-size:14px; font-weight:bold; border:none;"))
        iface_row = QHBoxLayout()
        iface_row.addWidget(QLabel("Interface:", styleSheet="color:#94A3B8; border:none;"))
        self.iface_box = QComboBox()
        self.iface_box.addItems(["eth0", "wlan0", "Wi-Fi", "Ethernet", "any"])
        self.iface_box.setStyleSheet(self.model_type.styleSheet())
        iface_row.addWidget(self.iface_box)
        iface_row.addStretch()
        c2l.addLayout(iface_row)
        layout.addWidget(card2)
        layout.addStretch()

    def _browse(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Model File", "",
            "Model Files (*.pkl *.joblib *.h5 *.pt);;All Files (*)")
        if path:
            self.model_path.setText(path)

    def _load(self):
        path = self.model_path.text().strip()
        if not path:
            QMessageBox.warning(self, "No Path", "Please select a model file first.")
            return
        ok = self.model.load(path)
        if ok:
            QMessageBox.information(self, "Success", f"Model loaded:\n{path}")
        else:
            QMessageBox.critical(self, "Error", "Failed to load model.")