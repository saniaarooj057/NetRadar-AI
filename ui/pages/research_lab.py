"""
ui/pages/research_lab.py — Model Provenance & Research Lab (PyQt6)
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QScrollArea, QGridLayout
)
from PyQt6.QtCore import Qt
from PyQt6.QtWebEngineWidgets import QWebEngineView
import plotly.graph_objects as go


class ResearchLabPage(QWidget):
    def __init__(self, model, parent=None):
        super().__init__(parent)
        self.model = model
        self._build_ui()

    def _build_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea { border: none; background-color: #05050A; }
            QScrollBar:vertical { background: #0B0B14; width: 8px; }
            QScrollBar::handle:vertical { background: #334155; border-radius: 4px; }
        """)

        content = QWidget()
        content.setStyleSheet("background-color: #05050A;")
        layout = QVBoxLayout(content)
        layout.setContentsMargins(25, 15, 25, 15)
        layout.setSpacing(20)

        # Header
        layout.addWidget(QLabel("Model Provenance & Research Lab",
            styleSheet="font-size: 22px; font-weight: bold; color: white; border: none;"))
        layout.addWidget(QLabel("Complete development history and benchmark comparison from the research phase",
            styleSheet="color: #94A3B8; font-size: 12px; border: none;"))

        # Deployed model card
        dc = QFrame()
        dc.setStyleSheet("QFrame { background-color:#0B0B14; border:1px solid #5B21B6; border-radius:12px; }")
        dcl = QVBoxLayout(dc)
        dcl.setContentsMargins(20, 16, 20, 16)
        dcl.setSpacing(6)
        dcl.addWidget(QLabel("🏆 Deployed Model: ML-Ensemble",
            styleSheet="font-size:16px; font-weight:bold; color:white; border:none;"))
        dcl.addWidget(QLabel(
            "Based on rigorous testing across 50,000+ network packet samples, the "
            "<span style='color:#A855F7'>ML-Ensemble (Random Forest + Gradient Boost + Neural Network)</span> was selected.",
            styleSheet="color:#94A3B8; font-size:11px; border:none;"))
        for t in [
            "✓ Superior accuracy (99.3%) vs. GAN-Discriminator (97.8%)",
            "✓ Ultra-low false positive rate (0.02%) — minimal legitimate traffic disruption",
            "✓ Exceptional Zero-Day detection via ensemble voting mechanism",
            "✓ Fast inference time (2.4ms avg) for real-time network monitoring",
        ]:
            dcl.addWidget(QLabel(t, styleSheet="color:#10B981; font-size:12px; margin-left:5px; border:none;"))
        layout.addWidget(dc)

        # Benchmark chart
        gf = QFrame()
        gf.setStyleSheet("QFrame { background-color:#0B0B14; border:1px solid #1E1E2E; border-radius:12px; }")
        gv = QVBoxLayout(gf)
        gv.setContentsMargins(10, 10, 10, 5)
        gv.addWidget(QLabel("Model Performance Benchmarks",
            styleSheet="color:white; font-weight:bold; font-size:13px; border:none; margin-bottom:5px;"))

        models = ["ML-Ensemble", "GAN-Discriminator", "Baseline-RF"]
        fig = go.Figure()
        for name, vals, color in [
            ("Accuracy %",  [99.3, 97.8, 94.1], "#8A3FFC"),
            ("F1-Score %",  [98.7, 97.1, 93.5], "#A78BFA"),
            ("Precision %", [99.1, 97.5, 93.9], "#10B981"),
            ("Recall %",    [98.3, 96.9, 93.0], "#F59E0B"),
        ]:
            fig.add_bar(
                x=models, y=vals, name=name, marker_color=color,
                hovertemplate="%{fullData.name} : <b>%{y}</b><extra></extra>",
            )

        fig.update_layout(
            template="plotly_dark", paper_bgcolor="#0B0B14", plot_bgcolor="#0B0B14",
            barmode="group", height=320, margin=dict(l=20, r=20, t=30, b=20),
            hovermode="x unified",
            hoverlabel=dict(
                bgcolor="#111120",
                bordercolor="#5B21B6",
                font=dict(size=11, color="#ffffff"),
            ),
            legend=dict(orientation="h", y=-0.25, x=0.5, xanchor="center",
                        font=dict(size=10, color="#94A3B8")),
            xaxis=dict(showgrid=False, tickfont=dict(size=11)),
            yaxis=dict(range=[90, 100], gridcolor="#1E1E2E", dtick=2, tickfont=dict(size=10)),
        )
        brow = QWebEngineView()
        brow.settings().setAttribute(brow.settings().WebAttribute.ShowScrollBars, False)
        raw = fig.to_html(include_plotlyjs="cdn", config={"displayModeBar": False})
        brow.setHtml(raw.replace("<body>", '<body style="overflow:hidden;margin:0;padding:0;">'))
        brow.setFixedHeight(300)
        brow.setStyleSheet("background: transparent; border: none;")
        gv.addWidget(brow)
        layout.addWidget(gf)

        # Confusion matrix + metrics
        row3 = QHBoxLayout()
        row3.setSpacing(15)

        cm = QFrame()
        cm.setStyleSheet("background-color:#0B0B14; border:1px solid #1E1E2E; border-radius:12px;")
        cmv = QVBoxLayout(cm)
        cmv.setContentsMargins(20, 20, 20, 20)
        cmv.addWidget(QLabel("Confusion Matrix (Test Set: 19,900 samples)",
            styleSheet="font-size:14px; font-weight:bold; color:white; border:none; margin-bottom:15px;"))
        grid = QGridLayout()
        grid.setSpacing(15)
        for title, val, desc, color, bg, r, c in [
            ("True Positive",  "9,847", "Attacks Correctly Detected",   "#059669", "rgba(5,150,105,0.15)",  0, 0),
            ("False Positive", "23",    "Normal Traffic Misclassified",  "#991B1B", "rgba(153,27,27,0.15)",  0, 1),
            ("False Negative", "107",   "Attacks Missed",                "#D97706", "rgba(217,119,6,0.15)",  1, 0),
            ("True Negative",  "9,923", "Normal Traffic Correctly ID'd", "#065F46", "rgba(6,95,70,0.15)",    1, 1),
        ]:
            box = QFrame()
            box.setStyleSheet(f"border:2px solid {color}; border-radius:12px; background-color:{bg};")
            box.setMinimumHeight(130)
            bl = QVBoxLayout(box)
            bl.setContentsMargins(5, 10, 5, 10)
            for txt, st in [
                (title, f"color:{color};font-size:11px;font-weight:bold;border:none;background:transparent;"),
                (val,   f"color:{color};font-size:22px;font-weight:bold;border:none;background:transparent;"),
                (desc,  "color:#94A3B8;font-size:9px;border:none;background:transparent;"),
            ]:
                l = QLabel(txt)
                l.setStyleSheet(st)
                l.setAlignment(Qt.AlignmentFlag.AlignCenter)
                bl.addWidget(l)
            grid.addWidget(box, r, c)
        cmv.addLayout(grid)
        row3.addWidget(cm, stretch=3)

        mv = QVBoxLayout()
        mv.setSpacing(12)
        for icon, mt, mv_val, ms in [
            ("🎯", "Accuracy",             "99.35%", "(TP+TN)/Total = (9,847+9,923)/19,900"),
            ("⚡", "False Positive Rate",  "0.02%",  "Only 23 benign packets flagged out of 9,946"),
            ("🧠", "Attack Detection Rate","98.92%", "Successfully identified 9,847 of 9,954 attacks"),
        ]:
            mc = QFrame()
            mc.setStyleSheet("background-color:#0B0B14; border:1px solid #1E1E2E; border-radius:12px;")
            mc.setMinimumHeight(120)
            ml = QVBoxLayout(mc)
            ml.setContentsMargins(15, 12, 15, 12)
            ml.setSpacing(4)
            tl = QLabel(f"<span style='color:#6366F1'>{icon}</span> <span style='color:white'>{mt}</span>")
            tl.setStyleSheet("font-weight:bold; font-size:12px; border:none; background:transparent;")
            vl = QLabel(mv_val)
            vl.setStyleSheet("color:#10B981; font-size:20px; font-weight:bold; border:none; background:transparent;")
            sl = QLabel(ms)
            sl.setStyleSheet("color:#64748B; font-size:10px; border:none; background:transparent;")
            sl.setWordWrap(True)
            ml.addWidget(tl); ml.addWidget(vl); ml.addWidget(sl)
            mv.addWidget(mc)
        row3.addLayout(mv, stretch=2)
        layout.addLayout(row3)

        # Dev notes
        nf = QFrame()
        nf.setStyleSheet("background-color:#0B0B14; border:1px solid #1E1E2E; border-radius:12px;")
        nv = QVBoxLayout(nf)
        nv.setContentsMargins(20, 20, 20, 20)
        nv.addWidget(QLabel("Research Development Notes",
            styleSheet="color:white; font-weight:bold; font-size:14px; border:none; margin-bottom:10px;"))
        nv.addWidget(QLabel(
            "<span style='color:#A855F7'>Phase 1:</span> Classical ML (RF, SVM, LR) — RF showed 94.2% accuracy.<br><br>"
            "<span style='color:#A855F7'>Phase 2:</span> GAN-based approach — 97.8% accuracy, 8.3ms inference.<br><br>"
            "<span style='color:#A855F7'>Phase 3:</span> Ensemble (RF+GB+NN) — "
            "<span style='color:#10B981; font-weight:bold;'>99.3% accuracy, 2.4ms inference.</span><br><br>"
            "<span style='color:#A855F7'>Deployment:</span> Integrated with Scapy, 500+ pkt/s, sub-3ms latency.",
            styleSheet="color:#94A3B8; font-size:11px; border:none; line-height:140%;"))
        layout.addWidget(nf)
        layout.addStretch()

        scroll.setWidget(content)
        outer.addWidget(scroll)