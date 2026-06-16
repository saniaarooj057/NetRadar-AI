"""
ui/pages/dashboard.py — Dashboard (PyQt6) with alerts (beep + popup + log)
"""

import time
import math
from collections import deque
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QPushButton, QScrollArea, QSizePolicy, QMessageBox
)
from PyQt6.QtCore import Qt, QTimer, pyqtSlot
from PyQt6.QtGui import (
    QPainter, QColor, QPen, QBrush, QPainterPath,
    QFont, QLinearGradient
)
from backend.alerts import AlertManager


# ── Wave Chart ─────────────────────────────────────────────────────────────────
class WaveChart(QWidget):
    def __init__(self, parent=None, max_points=80):
        super().__init__(parent)
        self.max_points = max_points
        self.data       = deque([0.0] * max_points, maxlen=max_points)
        self.timestamps = deque([""] * max_points,  maxlen=max_points)
        self._hover_x   = -1
        self.setFixedHeight(260)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setMouseTracking(True)

    def push(self, value: float, ts: str = ""):
        self.data.append(value)
        self.timestamps.append(ts if ts else time.strftime("%H:%M:%S"))
        self.update()

    def mouseMoveEvent(self, event):
        self._hover_x = event.pos().x()
        self.update()

    def leaveEvent(self, event):
        self._hover_x = -1
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        painter.fillRect(0, 0, w, h, QColor("#0d0d18"))

        pts = list(self.data)
        tss = list(self.timestamps)
        n   = len(pts)
        if n < 2:
            painter.end()
            return

        mx  = max(pts) if max(pts) > 0 else 100
        mag = 10 ** max(0, len(str(int(mx))) - 1)
        mx  = math.ceil(mx / mag) * mag

        pad_l, pad_r, pad_top, pad_bot = 52, 16, 20, 36
        cw = w - pad_l - pad_r
        ch = h - pad_top - pad_bot

        def xy(i, v):
            x = int(pad_l + i * cw / (n - 1))
            y = int(pad_top + (1.0 - v / mx) * ch)
            return x, y

        # Grid
        painter.setFont(QFont("Segoe UI", 8))
        for pct in [0.0, 0.25, 0.5, 0.75, 1.0]:
            val = mx * pct
            y   = int(pad_top + (1.0 - pct) * ch)
            painter.setPen(QPen(QColor("#1a1a2e"), 1))
            painter.drawLine(pad_l, y, w - pad_r, y)
            painter.setPen(QPen(QColor("#666688")))
            lbl = f"{int(val/1000)}k" if val >= 1000 else str(int(val))
            painter.drawText(2, y + 5, lbl)

        # Gradient fill
        path = QPainterPath()
        x0, y0 = xy(0, pts[0])
        path.moveTo(x0, pad_top + ch)
        path.lineTo(x0, y0)
        for i in range(1, n):
            xi, yi = xy(i, pts[i])
            xp, yp = xy(i-1, pts[i-1])
            cx = (xp + xi) // 2
            path.cubicTo(cx, yp, cx, yi, xi, yi)
        path.lineTo(pad_l + cw, pad_top + ch)
        path.closeSubpath()

        grad = QLinearGradient(0, pad_top, 0, pad_top + ch)
        grad.setColorAt(0.0, QColor(168, 85, 247, 180))
        grad.setColorAt(1.0, QColor(30,  10, 60,  20))
        painter.fillPath(path, QBrush(grad))

        # Line
        pen = QPen(QColor("#a855f7"), 2)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        for i in range(1, n):
            xi, yi = xy(i, pts[i])
            xp, yp = xy(i-1, pts[i-1])
            cx = (xp + xi) // 2
            pp = QPainterPath()
            pp.moveTo(xp, yp)
            pp.cubicTo(cx, yp, cx, yi, xi, yi)
            painter.drawPath(pp)

        # X labels
        painter.setPen(QPen(QColor("#555577")))
        painter.setFont(QFont("Segoe UI", 8))
        step = max(1, n // 10)
        for i in range(0, n, step):
            x, _ = xy(i, 0)
            lbl  = tss[i][3:8] if len(tss[i]) >= 8 else tss[i]
            painter.drawText(x - 14, h - 6, lbl)

        # Hover
        if pad_l <= self._hover_x <= w - pad_r:
            ratio = (self._hover_x - pad_l) / cw
            idx   = max(0, min(int(ratio * (n-1)), n-1))
            hx, hy = xy(idx, pts[idx])
            painter.setPen(QPen(QColor("#ffffff"), 1))
            painter.drawLine(hx, pad_top, hx, pad_top + ch)
            painter.setBrush(QBrush(QColor("#ffffff")))
            painter.setPen(QPen(QColor("#a855f7"), 2))
            painter.drawEllipse(hx-5, hy-5, 10, 10)
            ts_lbl  = tss[idx][3:8] if len(tss[idx]) >= 8 else tss[idx]
            pps_val = int(pts[idx])
            bw, bh  = 120, 52
            bx = hx + 14 if hx + 14 + bw < w - pad_r else hx - bw - 14
            by = max(pad_top, min(hy - 26, h - pad_bot - bh))
            painter.setBrush(QBrush(QColor("#1e1030")))
            painter.setPen(QPen(QColor("#a855f7"), 1))
            painter.drawRoundedRect(bx, by, bw, bh, 8, 8)
            painter.setPen(QPen(QColor("#ccccdd")))
            painter.setFont(QFont("Segoe UI", 9))
            painter.drawText(bx+10, by+20, ts_lbl)
            painter.setPen(QPen(QColor("#a855f7")))
            painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            painter.drawText(bx+10, by+38, f"pps : {pps_val:,}")

        painter.end()


# ── Dashboard Page ─────────────────────────────────────────────────────────────
class DashboardPage(QWidget):
    def __init__(self, sniffer, db=None, parent=None):
        super().__init__(parent)
        self.sniffer         = sniffer
        self.db              = db
        self._is_scanning    = False
        self._has_danger     = False
        self._total_metadata = 0
        self._anomalies      = 0
        self._bandwidth      = 0.0
        self._pps            = 0
        self._pending_acts   = []
        self.alert_mgr       = AlertManager(cooldown_sec=10)
        self._danger_alert   = None

        self._build_ui()

        self.sniffer.packet_captured.connect(self._on_packet)
        self.sniffer.stats_updated.connect(self._on_stats)

        # UI flush timer — only updates labels, NOT chart
        self._ui_timer = QTimer(self)
        self._ui_timer.timeout.connect(self._flush_ui)
        self._ui_timer.start(500)

    def _build_ui(self):
        # ── Outer scroll area ──────────────────────────────────────────────────
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea { border: none; background: #06060E; }
            QScrollBar:vertical { background:#0B0B14; width:6px; }
            QScrollBar::handle:vertical { background:#334155; border-radius:3px; }
            QScrollBar:horizontal { height: 0px; }
        """)

        container = QWidget()
        container.setStyleSheet("background: #06060E;")
        layout = QVBoxLayout(container)
        layout.setContentsMargins(30, 20, 30, 20)
        layout.setSpacing(16)

        # ── Header ─────────────────────────────────────────────────────────────
        h_row = QHBoxLayout()
        v_h   = QVBoxLayout()
        v_h.setSpacing(4)
        v_h.addWidget(QLabel("NetRadar  Command Center",
            styleSheet="font-size:24px; font-weight:bold; border:none; color:white;"))
        self.status_lbl = QLabel("● System Standby — Click START to begin scanning",
            styleSheet="color:#6B7280; font-size:12px; border:none;")
        v_h.addWidget(self.status_lbl)
        h_row.addLayout(v_h)
        h_row.addStretch()

        self.scan_btn = QPushButton("▶  START LIVE SCANNING")
        self.scan_btn.setFixedSize(230, 46)
        self.scan_btn.setStyleSheet(self._btn_css("#5B21B6", "#6D28D9"))
        self.scan_btn.clicked.connect(self._toggle_scanning)
        h_row.addWidget(self.scan_btn)
        layout.addLayout(h_row)

        # ── Stat cards ─────────────────────────────────────────────────────────
        cards_row = QHBoxLayout()
        cards_row.setSpacing(16)
        self.bw_lbl  = self._card(cards_row, "Bandwidth Flow",    "0.0 MB/s", "#5B21B6")
        self.mt_lbl  = self._card(cards_row, "Metadata Analyzed",  "0",        "#2563EB")
        self.an_lbl  = self._card(cards_row, "Anomalies Detected", "0",        "#059669")
        self.net_lbl = self._card(cards_row, "Network Status",     "✓ SAFE",   "#D97706", vc="#10B981")
        layout.addLayout(cards_row)

        # ── Bottom row: intel card + activity ───────────────────────────────────
        bottom = QHBoxLayout()
        bottom.setSpacing(16)

        # Intel card
        intel = QFrame()
        intel.setStyleSheet(
            "QFrame { background-color:#0B0B14; border:1px solid #1E1E2E; border-radius:16px; }")
        iv = QVBoxLayout(intel)
        iv.setContentsMargins(22, 18, 22, 18)
        iv.setSpacing(6)

        # Intel header
        ch = QHBoxLayout()
        cl = QVBoxLayout()
        cl.setSpacing(2)
        cl.addWidget(QLabel("Unified Intelligence Core",
            styleSheet="font-size:18px; font-weight:bold; border:none; color:white;"))
        eng = QLabel("<font color='#6B7280'>Active Engine:</font> <font color='#2563EB'>Decision Tree (CIC-IDS-2017)</font>")
        eng.setStyleSheet("font-size:13px; border:none;")
        cl.addWidget(eng)
        ch.addLayout(cl)
        ch.addStretch()
        why = QPushButton("⊙ Why?")
        why.setStyleSheet("""
            QPushButton { background:#1e1a2e; color:#aaaacc;
                border:1px solid #3a2e5e; border-radius:16px;
                padding:6px 16px; font-size:12px; }
            QPushButton:hover { background:#2e2a4e; }
        """)
        ch.addWidget(why)
        iv.addLayout(ch)

        # Chart — fixed height, no overlap
        self.wave_chart = WaveChart()
        iv.addWidget(self.wave_chart)

        # PPS — BELOW chart, separated
        pps_row = QVBoxLayout()
        pps_row.setSpacing(2)
        self._pps_label = QLabel("0 PPS")
        self._pps_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._pps_label.setStyleSheet(
            "color:#a855f7; font-size:40px; font-weight:bold; border:none;")
        unit_lbl = QLabel("PACKETS PER SECOND")
        unit_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        unit_lbl.setStyleSheet(
            "color:#4B5563; font-size:10px; letter-spacing:3px; border:none;")
        pps_row.addWidget(self._pps_label)
        pps_row.addWidget(unit_lbl)
        iv.addLayout(pps_row)

        # Active badge — small pill
        self.stream_badge = QLabel(
            "○  Standby — Press START LIVE SCANNING",
            alignment=Qt.AlignmentFlag.AlignCenter)
        self.stream_badge.setFixedHeight(34)
        self.stream_badge.setStyleSheet(
            "background:#111120; color:#6B7280;"
            "border:1px solid #2e2e4e; border-radius:17px;"
            "padding:0px 20px; font-size:11px;")
        iv.addWidget(self.stream_badge, 0, Qt.AlignmentFlag.AlignCenter)

        bottom.addWidget(intel, stretch=2)

        # Activity panel
        act_frame = QFrame()
        act_frame.setFixedWidth(300)
        act_frame.setStyleSheet(
            "QFrame { background-color:#0B0B14; border:1px solid #1E1E2E; border-radius:16px; }")
        av = QVBoxLayout(act_frame)
        av.setContentsMargins(16, 16, 16, 16)
        av.setSpacing(8)
        av.addWidget(QLabel("Recent Activity",
            styleSheet="font-size:16px; font-weight:bold; border:none; color:white;"))

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("""
            QScrollArea { border:none; background:transparent; }
            QScrollBar:vertical { width:0px; background:transparent; }
            QScrollBar::handle:vertical { background:transparent; }
        """)
        self.scroll_content = QWidget()
        self.scroll_content.setStyleSheet("background:transparent; border:none;")
        self.scroll_layout = QVBoxLayout(self.scroll_content)
        self.scroll_layout.setSpacing(4)
        self.scroll_layout.addStretch()
        self.scroll_area.setWidget(self.scroll_content)
        av.addWidget(self.scroll_area)
        bottom.addWidget(act_frame, stretch=1)

        layout.addLayout(bottom)
        layout.addStretch()

        scroll.setWidget(container)
        outer.addWidget(scroll)

    # ── Helpers ────────────────────────────────────────────────────────────────
    def _btn_css(self, bg, hover):
        return f"""
            QPushButton {{ background:{bg}; color:white;
                border:none; border-radius:10px;
                font-size:13px; font-weight:bold; }}
            QPushButton:hover {{ background:{hover}; }}
        """

    def _card(self, layout, title, val, b_color, vc="#FFFFFF"):
        card = QFrame()
        card.setFixedHeight(120)
        card.setStyleSheet(
            "QFrame { background:#0B0B14; border:1px solid #1E1E2E; border-radius:12px; }")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(16, 12, 16, 12)
        ibox = QFrame()
        ibox.setFixedSize(28, 28)
        ibox.setStyleSheet(f"background:{b_color}; border-radius:7px;")
        cl.addWidget(ibox)
        cl.addStretch()
        cl.addWidget(QLabel(title,
            styleSheet="color:#94A3B8; font-size:11px; border:none;"))
        lbl = QLabel(val)
        lbl.setStyleSheet(f"color:{vc}; font-size:20px; font-weight:bold; border:none;")
        cl.addWidget(lbl)
        layout.addWidget(card)
        return lbl

    def _add_activity_widget(self, text, color):
        if " | " in text:
            msg, ts = text.rsplit(" | ", 1)
            ts = ts[-8:] if len(ts) > 8 else ts
        else:
            msg, ts = text, ""

        item = QFrame()
        item.setStyleSheet(
            "background:transparent; border:none; border-bottom:1px solid #1a1a2e;")
        il = QHBoxLayout(item)
        il.setContentsMargins(4, 8, 4, 8)
        il.setSpacing(10)

        dot = QLabel("●")
        dot.setFixedWidth(14)
        dot.setStyleSheet(f"color:{color}; font-size:12px; border:none;")
        il.addWidget(dot, 0, Qt.AlignmentFlag.AlignTop)

        txt_block = QVBoxLayout()
        txt_block.setSpacing(2)
        msg_lbl = QLabel(msg)
        msg_lbl.setStyleSheet(
            f"color:#e2e8f0; font-size:12px; font-weight:500; border:none;")
        msg_lbl.setWordWrap(True)
        ts_lbl = QLabel(ts)
        ts_lbl.setStyleSheet("color:#4B5563; font-size:10px; border:none;")
        txt_block.addWidget(msg_lbl)
        txt_block.addWidget(ts_lbl)
        il.addLayout(txt_block)

        self.scroll_layout.insertWidget(0, item)
        if self.scroll_layout.count() > 22:
            old_item = self.scroll_layout.takeAt(self.scroll_layout.count() - 1)
            if old_item and old_item.widget():
                old_item.widget().deleteLater()

    # ── Sniffer signals — just store, no UI ───────────────────────────────────
    @pyqtSlot(dict)
    def _on_packet(self, pkt):
        self._total_metadata += 1
        label = pkt["label"]
        if label in ("WARNING", "DANGER"):
            self._anomalies += 1
        if label == "DANGER":
            self._has_danger = True

        color = {"SAFE": "#10B981", "WARNING": "#F59E0B", "DANGER": "#EF4444"}.get(label, "#10B981")
        if label == "SAFE":
            msg = f"Normal {pkt['service']} from {pkt['src_ip']} | {pkt['timestamp']}"
        elif label == "WARNING":
            msg = f"Suspicious {pkt.get('attack_type','?')} | {pkt['timestamp']}"
        else:
            msg = f"Detected {pkt.get('attack_type','attack')} from {pkt['src_ip']} | {pkt['timestamp']}"

        self._pending_acts.append((msg, color))
        if len(self._pending_acts) > 5:
            self._pending_acts = self._pending_acts[-5:]

        # alert on DANGER (beep + log now; popup shown by flush timer)
        if self.alert_mgr.handle(pkt):
            self._danger_alert = pkt

    @pyqtSlot(dict)
    def _on_stats(self, stats):
        self._pps       = stats.get("pps", 0)
        self._bandwidth = stats.get("bandwidth", 0.0)

    # ── UI flush every 500ms ──────────────────────────────────────────────────
    def _flush_ui(self):
        self.bw_lbl.setText(f"{self._bandwidth} MB/s")
        self.mt_lbl.setText(f"{self._total_metadata:,}")
        self.an_lbl.setText(str(self._anomalies))
        self._pps_label.setText(f"{self._pps:,} PPS")

        if self._is_scanning:
            self.wave_chart.push(float(self._pps), time.strftime("%H:%M:%S"))

        if self._has_danger:
            self.net_lbl.setText("⚠ UNDER ATTACK")
            self.net_lbl.setStyleSheet(
                "color:#EF4444; font-size:20px; font-weight:bold; border:none;")

        for msg, color in self._pending_acts[:3]:
            self._add_activity_widget(msg, color)
        self._pending_acts.clear()

        # show popup for a new DANGER alert (on GUI thread)
        if self._danger_alert:
            r = self._danger_alert
            self._danger_alert = None
            QMessageBox.warning(self, "⚠ Threat Detected",
                f"Attack: {r.get('attack_type','?')}\n"
                f"From: {r.get('src_ip','?')}\n"
                f"Service: {r.get('service','?')}\n"
                f"Confidence: {r.get('confidence',0)*100:.0f}%")

    # ── Toggle ────────────────────────────────────────────────────────────────
    def _toggle_scanning(self):
        self._is_scanning = not self._is_scanning
        if self._is_scanning:
            self.scan_btn.setText("⏹  STOP LIVE SCANNING")
            self.scan_btn.setStyleSheet(self._btn_css("#991B1B", "#B91C1C"))
            self.status_lbl.setText("● Local Execution Mode: No Data Sent to Cloud")
            self.status_lbl.setStyleSheet("color:#10B981; font-size:12px; border:none;")
            self.stream_badge.setText("● Real-time Packet Stream Analysis... Active")
            self.stream_badge.setStyleSheet(
                "background:#0d1f14; color:#10B981;"
                "border:1px solid #10B981; border-radius:17px;"
                "padding:0px 20px; font-size:11px;")
            self.sniffer.is_scanning = True
            if not self.sniffer.isRunning():
                self.sniffer.start()
        else:
            self.scan_btn.setText("▶  START LIVE SCANNING")
            self.scan_btn.setStyleSheet(self._btn_css("#5B21B6", "#6D28D9"))
            self.status_lbl.setText("● System Standby — Click START to begin scanning")
            self.status_lbl.setStyleSheet("color:#6B7280; font-size:12px; border:none;")
            self.stream_badge.setText("○  Standby — Press START LIVE SCANNING")
            self.stream_badge.setStyleSheet(
                "background:#111120; color:#6B7280;"
                "border:1px solid #2e2e4e; border-radius:17px;"
                "padding:0px 20px; font-size:11px;")
            self.sniffer.is_scanning = False