"""
ui/pages/sensor.py — Live Network Sensor screen (PyQt6)
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView
)
from PyQt6.QtCore import Qt, pyqtSlot
from PyQt6.QtGui import QColor


class SensorPage(QWidget):
    def __init__(self, sniffer, parent=None):
        super().__init__(parent)
        self.sniffer  = sniffer
        self._total   = 0
        self._safe    = 0
        self._susp    = 0
        self._danger  = 0
        self._paused  = False
        self._build_ui()
        self.sniffer.packet_captured.connect(self._on_packet)

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 20, 30, 20)
        layout.setSpacing(20)

        # Header
        layout.addWidget(QLabel("Live Network Sensor",
            styleSheet="font-size: 26px; font-weight: bold; color: white; border: none;"))

        status_h = QHBoxLayout()
        self.status_dot = QLabel("● Real-time Sniffing Active",
            styleSheet="color: #10B981; font-size: 13px; border: none;")
        status_h.addWidget(self.status_dot)
        status_h.addSpacing(20)
        self.pause_btn = QPushButton("Pause")
        self.pause_btn.setFixedSize(90, 32)
        self.pause_btn.setStyleSheet(
            "background-color:#5B21B6; color:white; border:none; border-radius:8px; font-size:12px; font-weight:bold;")
        self.pause_btn.clicked.connect(self._toggle_pause)
        status_h.addWidget(self.pause_btn)
        status_h.addStretch()
        layout.addLayout(status_h)

        # Counter cards
        cards = QHBoxLayout()
        cards.setSpacing(14)
        self.lbl_total  = self._counter_card(cards, "Total Packets",    "0", "#374151", "#6B7280")
        self.lbl_safe   = self._counter_card(cards, "Safe Traffic",     "0", "#065F46", "#10B981")
        self.lbl_susp   = self._counter_card(cards, "Suspicious",       "0", "#92400E", "#F59E0B")
        self.lbl_danger = self._counter_card(cards, "Critical Threats", "0", "#991B1B", "#EF4444")
        layout.addLayout(cards)

        # Table
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(
            ["Timestamp", "Source IP", "Service", "Feature Vector", "AI Confidence", "Status"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #0B0B14; color: white;
                border: 1px solid #1E293B; border-radius: 12px;
                gridline-color: #1a1a2e;
            }
            QHeaderView::section {
                background-color: #0a0a15; color: #666688;
                font-size: 11px; padding: 10px;
                border: none; border-bottom: 1px solid #1e1e2e;
            }
            QTableWidget::item { padding: 6px; border: none; }
        """)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table)

    def _counter_card(self, layout, title, val, bg, color):
        card = QFrame()
        card.setFixedHeight(100)
        card.setStyleSheet(f"background-color:{bg}22; border:1px solid {color}55; border-radius:10px;")
        cv = QVBoxLayout(card)
        cv.setContentsMargins(16, 12, 16, 12)
        lbl_t = QLabel(title)
        lbl_t.setStyleSheet(f"color:{color}; font-size:11px; border:none;")
        lbl_v = QLabel(val)
        lbl_v.setStyleSheet(f"color:{color}; font-size:24px; font-weight:bold; border:none;")
        cv.addWidget(lbl_t)
        cv.addWidget(lbl_v)
        layout.addWidget(card)
        return lbl_v

    @pyqtSlot(dict)
    def _on_packet(self, pkt: dict):
        if self._paused:
            return

        label = pkt["label"]
        self._total += 1
        if label == "SAFE":
            self._safe += 1
        elif label == "WARNING":
            self._susp += 1
        else:
            self._danger += 1

        self.lbl_total.setText(str(self._total))
        self.lbl_safe.setText(str(self._safe))
        self.lbl_susp.setText(str(self._susp))
        self.lbl_danger.setText(str(self._danger))

        # Insert row
        self.table.insertRow(0)
        feats = pkt.get("features", [])
        feat_str = "[" + ", ".join(str(f) for f in feats[:3]) + "...]"

        colors = {"SAFE": "#10B981", "WARNING": "#F59E0B", "DANGER": "#EF4444"}
        c = colors.get(label, "#10B981")

        for i, val in enumerate([
            pkt["timestamp"][-8:] if len(str(pkt["timestamp"])) > 8 else pkt["timestamp"],
            pkt["src_ip"],
            pkt["service"],
            feat_str,
            f"{pkt['confidence']*100:.1f}%",
            label,
        ]):
            item = QTableWidgetItem(str(val))
            if i == 1:
                item.setForeground(QColor("#2563EB"))
            elif i == 5:
                item.setForeground(QColor(c))
            self.table.setItem(0, i, item)

        if self.table.rowCount() > 200:
            self.table.removeRow(200)

    def _toggle_pause(self):
        self._paused = not self._paused
        if self._paused:
            self.pause_btn.setText("Resume")
            self.pause_btn.setStyleSheet(
                "background-color:#374151; color:white; border:none; border-radius:8px; font-size:12px; font-weight:bold;")
            self.sniffer.pause()
            self.status_dot.setText("● Paused")
            self.status_dot.setStyleSheet("color:#F59E0B; font-size:13px; border:none;")
        else:
            self.pause_btn.setText("Pause")
            self.pause_btn.setStyleSheet(
                "background-color:#5B21B6; color:white; border:none; border-radius:8px; font-size:12px; font-weight:bold;")
            self.sniffer.resume()
            self.status_dot.setText("● Real-time Sniffing Active")
            self.status_dot.setStyleSheet("color:#10B981; font-size:13px; border:none;")