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
        dcl.addWidget(QLabel("🏆 Deployed Model: ML Model",
            styleSheet="font-size:16px; font-weight:bold; color:white; border:none;"))
        dcl.addWidget(QLabel(
            "After comparing both approaches, the "
            "<span style='color:#A855F7'>ML Model (Decision Tree with 11 features)</span> was selected over the GAN approach.",
            styleSheet="color:#94A3B8; font-size:11px; border:none;"))
        for t in [
            "✓ Superior accuracy: ML Model (99.43%) vs. GAN (68.0%)",
            "✓ High recall (98.38%) — catches almost all real attacks",
            "✓ Reliable multi-class attack detection across all threat categories",
            "✓ Lightweight Decision Tree — fast inference for real-time monitoring",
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

        models = ["ML Model", "GAN-Discriminator", "Decision Tree-LDA"]
        fig = go.Figure()
        # Order per bar group: [ML Model, GAN, DT-LDA]
        for name, vals, color in [
            ("Accuracy %",  [99.43, 68.0, 98.96], "#8A3FFC"),
            ("F1-Score %",  [87.86, 77.0, 87.33], "#A78BFA"),
            ("Precision %", [85.45, 71.0, 85.27], "#10B981"),
            ("Recall %",    [98.38, 84.0, 98.64], "#F59E0B"),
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
            yaxis=dict(range=[60, 100], gridcolor="#1E1E2E", dtick=5, tickfont=dict(size=10)),
        )
        brow = QWebEngineView()
        brow.settings().setAttribute(brow.settings().WebAttribute.ShowScrollBars, False)
        raw = fig.to_html(include_plotlyjs="cdn", config={"displayModeBar": False})
        brow.setHtml(raw.replace("<body>", '<body style="overflow:hidden;margin:0;padding:0;">'))
        brow.setFixedHeight(300)
        brow.setStyleSheet("background: transparent; border: none;")
        gv.addWidget(brow)
        layout.addWidget(gf)

        # Confusion matrix — soft, light styling
        row3 = QHBoxLayout()
        row3.setSpacing(15)

        cm = QFrame()
        cm.setStyleSheet("background-color:#0B0B14; border:1px solid #1E1E2E; border-radius:12px;")
        cmv = QVBoxLayout(cm)
        cmv.setContentsMargins(20, 20, 20, 20)
        cmv.addWidget(QLabel("Confusion Matrix — Deployed ML Model",
            styleSheet="font-size:14px; font-weight:bold; color:white; border:none; margin-bottom:15px;"))
        grid = QGridLayout()
        grid.setSpacing(15)
        # border_color = soft/light border, text_color = light text, bg = very transparent fill
        for title, val, desc, border_color, text_color, bg, r, c in [
            ("True Positive",  "82,723",  "Attacks Correctly Detected",    "rgba(34,197,94,0.35)",  "#86EFAC", "rgba(34,197,94,0.06)",   0, 0),
            ("True Negative",  "369,896", "Normal Traffic Correctly ID'd", "rgba(249,115,22,0.35)", "#FDBA74", "rgba(249,115,22,0.06)",  0, 1),
            ("False Positive", "2,475",   "Normal Traffic Misclassified",  "rgba(245,158,11,0.35)", "#FCD34D", "rgba(245,158,11,0.06)",  1, 0),
            ("False Negative", "99",      "Attacks Missed",                "rgba(239,68,68,0.35)",  "#FCA5A5", "rgba(239,68,68,0.06)",   1, 1),
        ]:
            box = QFrame()
            box.setStyleSheet(f"border:1px solid {border_color}; border-radius:12px; background-color:{bg};")
            box.setMinimumHeight(130)
            bl = QVBoxLayout(box)
            bl.setContentsMargins(5, 10, 5, 10)
            for txt, st in [
                (title, f"color:{text_color};font-size:12px;font-weight:bold;border:none;background:transparent;"),
                (val,   f"color:{text_color};font-size:22px;font-weight:bold;border:none;background:transparent;"),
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
            ("🎯", "ML Model (Deployed)", "99.43%", "Decision Tree with 11 manual features"),
            ("🧬", "GAN",                 "68.0%",  "Generative-adversarial approach (alternative)"),
            ("📉", "Decision Tree-LDA",   "98.96%", "LDA dimensionality reduction variant"),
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
            "<span style='color:#A855F7'>Model 1 — ML Model (Decision Tree, 11 features):</span> manual feature selection on CIC-IDS-2017 — 99.43% accuracy, 98.38% recall.<br><br>"
            "<span style='color:#A855F7'>Model 2 — GAN:</span> generative-adversarial approach evaluated as an alternative — 68.0% accuracy.<br><br>"
            "<span style='color:#A855F7'>Comparison:</span> Both models were benchmarked on the same test set; the "
            "<span style='color:#10B981; font-weight:bold;'>ML Model (Decision Tree) performed best and was selected for deployment.</span><br><br>"
            "<span style='color:#A855F7'>Deployment:</span> Integrated with live Scapy capture for real-time flow classification.",
            styleSheet="color:#94A3B8; font-size:11px; border:none; line-height:140%;"))
        layout.addWidget(nf)
        layout.addStretch()

        scroll.setWidget(content)
        outer.addWidget(scroll)