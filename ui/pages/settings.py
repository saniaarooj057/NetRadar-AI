"""
ui/pages/settings.py — Settings (PyQt6)
- Model is fully embedded & auto-loaded (no manual loading)
- Shows model status + info
- Network interface picker with friendly names (Wi-Fi / Ethernet) + IP
"""

import os
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QPushButton, QComboBox, QMessageBox, QScrollArea
)
from PyQt6.QtCore import Qt

_BASE_DIR  = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODEL_PATH = os.path.join(_BASE_DIR, "models", "model1_dt_80_20.pkl")


class SettingsPage(QWidget):
    def __init__(self, model, sniffer, parent=None):
        super().__init__(parent)
        self.model   = model
        self.sniffer = sniffer
        self._build_ui()

    # ── UI ──────────────────────────────────────────────────────────────────
    def _build_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea { border:none; background:#06060E; }
            QScrollBar:vertical { background:#0B0B14; width:6px; }
            QScrollBar::handle:vertical { background:#334155; border-radius:3px; }
        """)
        container = QWidget()
        container.setStyleSheet("background:#06060E;")
        layout = QVBoxLayout(container)
        layout.setContentsMargins(40, 30, 40, 30)
        layout.setSpacing(20)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        layout.addWidget(QLabel("⚙  Settings",
            styleSheet="color:white; font-size:22px; font-weight:bold; border:none;"))

        layout.addWidget(self._model_status_card())
        layout.addWidget(self._model_info_card())
        layout.addWidget(self._interface_card())
        layout.addStretch()

        scroll.setWidget(container)
        outer.addWidget(scroll)

    # ── Active model status ─────────────────────────────────────────────────
    def _model_status_card(self):
        card = QFrame()
        card.setStyleSheet(
            "QFrame { background:#0B0B14; border:2px solid #059669; border-radius:12px; }")
        v = QVBoxLayout(card)
        v.setContentsMargins(22, 18, 22, 18)
        v.setSpacing(10)

        v.addWidget(QLabel("✅  Active Model (Auto-Loaded at Startup)",
            styleSheet="color:#10B981; font-size:14px; font-weight:bold; border:none;"))

        model_loaded = self.model.model is not None
        enc_loaded   = self.model.encoder is not None
        ms = "✓  Loaded" if model_loaded else "✗  Not Found"
        es = "✓  Loaded" if enc_loaded   else "✗  Not Found"
        mc = "#10B981" if model_loaded else "#EF4444"
        ec = "#10B981" if enc_loaded   else "#EF4444"

        for label_text, value, color in [
            ("Model File:",   f"model1_dt_80_20.pkl    {ms}",     mc),
            ("Encoder File:", f"label_encoder_model1.pkl    {es}", ec),
            ("Status:",       "Embedded — runs automatically, no setup needed", "#94A3B8"),
        ]:
            row = QHBoxLayout()
            lbl = QLabel(label_text); lbl.setFixedWidth(110)
            lbl.setStyleSheet("color:#94A3B8; font-size:11px; border:none;")
            val = QLabel(value); val.setWordWrap(True)
            val.setStyleSheet(f"color:{color}; font-size:11px; border:none;")
            row.addWidget(lbl); row.addWidget(val); row.addStretch()
            v.addLayout(row)
        return card

    # ── Model info (good for viva/demo) ─────────────────────────────────────
    def _model_info_card(self):
        card = QFrame()
        card.setStyleSheet(
            "QFrame { background:#0B0B14; border:1px solid #1E1E2E; border-radius:12px; }")
        v = QVBoxLayout(card)
        v.setContentsMargins(22, 18, 22, 18)
        v.setSpacing(10)
        v.addWidget(QLabel("Model Information",
            styleSheet="color:white; font-size:14px; font-weight:bold; border:none;"))

        try:
            classes = ", ".join(map(str, self.model.encoder.classes_)) if self.model.encoder else "—"
        except Exception:
            classes = "—"

        rows = [
            ("Algorithm:",  "Decision Tree Classifier (80/20 split)"),
            ("Dataset:",    "CIC-IDS-2017"),
            ("Features:",   "11 flow-based metadata features"),
            ("Detects:",    classes),
            ("Severity:",   "BENIGN → SAFE   |   PortScan → WARNING   |   Brute Force, Bot, DoS, DDoS → DANGER"),
            ("Analysis:",   "Metadata only (no payload) — privacy-friendly, works on encrypted traffic"),
        ]
        for label_text, value in rows:
            row = QHBoxLayout()
            lbl = QLabel(label_text); lbl.setFixedWidth(90)
            lbl.setStyleSheet("color:#94A3B8; font-size:11px; border:none;")
            val = QLabel(value); val.setWordWrap(True)
            val.setStyleSheet("color:#CBD5E1; font-size:11px; border:none;")
            row.addWidget(lbl); row.addWidget(val); row.addStretch()
            v.addLayout(row)
        return card

    # ── Network interface (friendly names) ──────────────────────────────────
    def _interface_card(self):
        card = QFrame()
        card.setStyleSheet(
            "QFrame { background:#0B0B14; border:1px solid #1E1E2E; border-radius:12px; }")
        v = QVBoxLayout(card)
        v.setContentsMargins(22, 18, 22, 18)
        v.setSpacing(12)
        v.addWidget(QLabel("Network Interface",
            styleSheet="color:white; font-size:14px; font-weight:bold; border:none;"))
        v.addWidget(QLabel("Choose the adapter your internet is on (Wi-Fi at home, Ethernet on LAN).",
            styleSheet="color:#6B7280; font-size:11px; border:none;"))

        row = QHBoxLayout()
        row.addWidget(QLabel("Interface:", styleSheet="color:#94A3B8; border:none;"))
        self.iface_box = QComboBox()
        self.iface_box.setStyleSheet("""
            QComboBox { background:#1a1a2e; color:#ccccdd;
                border:1px solid #2e2e4e; border-radius:6px;
                padding:7px 12px; font-size:12px; min-width:340px; }
            QComboBox::drop-down { border:none; width:24px; }
            QComboBox QAbstractItemView {
                background:#1a1a2e; color:#ccccdd;
                border:1px solid #3a3a5e; selection-background-color:#5B21B6; }
        """)
        self._populate_interfaces()
        apply_btn = QPushButton("Apply Interface")
        apply_btn.setStyleSheet(
            "background:#2563EB; color:white; border:none; border-radius:6px;"
            "padding:8px 20px; font-weight:bold; font-size:12px;")
        apply_btn.clicked.connect(self._apply_interface)
        row.addWidget(self.iface_box); row.addWidget(apply_btn); row.addStretch()
        v.addLayout(row)
        return card

    def _populate_interfaces(self):
        """Show friendly names (Wi-Fi, Ethernet) + IP; store real name as data."""
        active_index = -1
        try:
            from scapy.arch.windows import get_windows_if_list
            ifaces = get_windows_if_list()
            i = 0
            for itf in ifaces:
                name = itf.get("name", "")
                ips  = itf.get("ips", []) or []
                ipv4 = next((ip for ip in ips if ":" not in ip), "")
                display = f"{name}    ({ipv4})" if ipv4 else name
                self.iface_box.addItem(display, userData=name)
                # auto-select the active adapter (real internet IP)
                if ipv4 and not ipv4.startswith("169.254") and not ipv4.startswith("127."):
                    if active_index == -1:
                        active_index = i
                i += 1
            if active_index >= 0:
                self.iface_box.setCurrentIndex(active_index)
                self.sniffer.set_interface(self.iface_box.itemData(active_index))
        except Exception:
            # fallback: raw list
            try:
                from scapy.all import get_if_list
                for n in get_if_list():
                    self.iface_box.addItem(n, userData=n)
            except Exception:
                for n in ["Wi-Fi", "Ethernet"]:
                    self.iface_box.addItem(n, userData=n)

    def _apply_interface(self):
        name = self.iface_box.currentData() or self.iface_box.currentText().strip()
        self.sniffer.set_interface(name)
        QMessageBox.information(self, "Interface Set",
            f"Capture interface set to:\n{self.iface_box.currentText()}\n\n"
            "Takes effect when you next press START.")