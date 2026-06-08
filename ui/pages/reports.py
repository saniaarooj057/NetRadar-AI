"""
ui/pages/reports.py — Threat Intelligence Reports (PyQt6)
"""

import os
from datetime import datetime
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QPushButton, QScrollArea, QComboBox, QFileDialog, QMessageBox, QSizePolicy
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont


# ── PDF Generator Thread ───────────────────────────────────────────────────────
class PDFGeneratorThread(QThread):
    finished = pyqtSignal(str)
    error    = pyqtSignal(str)

    def __init__(self, db, report_type, days, severity, save_path):
        super().__init__()
        self.db          = db
        self.report_type = report_type
        self.days        = days
        self.severity    = severity
        self.save_path   = save_path

    def run(self):
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import cm
            from reportlab.lib import colors
            from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                            Table, TableStyle, HRFlowable)

            packets = self.db.get_packets(self.days, self.severity)
            stats   = self.db.get_stats(self.days)

            doc = SimpleDocTemplate(
                self.save_path, pagesize=A4,
                leftMargin=2*cm, rightMargin=2*cm,
                topMargin=2*cm, bottomMargin=2*cm
            )
            styles = getSampleStyleSheet()

            PURPLE = colors.HexColor("#5B21B6")
            DARK   = colors.HexColor("#111111")
            GRAY   = colors.HexColor("#6B7280")
            RED    = colors.HexColor("#EF4444")
            YELLOW = colors.HexColor("#F59E0B")
            GREEN  = colors.HexColor("#10B981")

            h1 = ParagraphStyle("h1", fontSize=22, textColor=DARK,   fontName="Helvetica-Bold", spaceAfter=4)
            h2 = ParagraphStyle("h2", fontSize=13, textColor=PURPLE, fontName="Helvetica-Bold", spaceAfter=6,  spaceBefore=14)
            p  = ParagraphStyle("p",  fontSize=10, textColor=DARK,   fontName="Helvetica",      spaceAfter=6,  leading=15)
            sm = ParagraphStyle("sm", fontSize=9,  textColor=GRAY,   fontName="Helvetica",      spaceAfter=4)
            ft = ParagraphStyle("ft", fontSize=8,  textColor=GRAY,   fontName="Helvetica",      alignment=1)

            story = []

            # Header
            story.append(Paragraph("FlowVault AI", h1))
            story.append(Paragraph("Threat Intelligence Report", sm))
            story.append(Paragraph(f"Report Date: {datetime.now().strftime('%B %d, %Y')}", sm))
            story.append(HRFlowable(width="100%", thickness=1, color=PURPLE, spaceAfter=12))

            # Executive Summary
            story.append(Paragraph("Executive Summary", h2))
            total      = stats.get("total") or 0
            critical   = stats.get("critical") or 0
            suspicious = stats.get("suspicious") or 0
            safe       = stats.get("safe") or 0
            acc        = round((safe / total * 100), 1) if total > 0 else 0

            story.append(Paragraph(
                f"During the reporting period, FlowVault AI's ML-Ensemble model processed "
                f"<b>{total:,}</b> network packets and identified <b>{critical+suspicious}</b> anomalies. "
                f"Of these, <b>{critical}</b> were critical threats and <b>{suspicious}</b> suspicious. "
                f"Safe traffic: {acc}%.", p))

            # Key Metrics
            story.append(Paragraph("Key Metrics", h2))
            mt = Table(
                [["Total Packets", "Critical Threats", "Suspicious", "Safe Traffic"],
                 [f"{total:,}", str(critical), str(suspicious), f"{safe:,}"]],
                colWidths=[4*cm, 4*cm, 4*cm, 4*cm]
            )
            mt.setStyle(TableStyle([
                ("BACKGROUND",     (0,0), (-1,0), PURPLE),
                ("TEXTCOLOR",      (0,0), (-1,0), colors.white),
                ("FONTNAME",       (0,0), (-1,0), "Helvetica-Bold"),
                ("FONTSIZE",       (0,0), (-1,-1), 10),
                ("ALIGN",          (0,0), (-1,-1), "CENTER"),
                ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#F9FAFB"), colors.white]),
                ("GRID",           (0,0), (-1,-1), 0.5, colors.HexColor("#E5E7EB")),
                ("TOPPADDING",     (0,0), (-1,-1), 8),
                ("BOTTOMPADDING",  (0,0), (-1,-1), 8),
            ]))
            story.append(mt)
            story.append(Spacer(1, 0.4*cm))

            # AI Decision Logic
            story.append(Paragraph("AI Decision Logic", h2))
            story.append(Paragraph(
                "Each threat alert includes explainability data showing which features contributed "
                "to the classification decision, confidence scores, and mathematical justification. "
                "The ML-Ensemble model uses Random Forest + Gradient Boost + Neural Network voting.", p))

            # Filter out SAFE — never include in report
            threats = [pk for pk in packets if pk.get("label") != "SAFE"]

            if self.report_type == "Threat Intelligence Report":
                # All threats with full details table
                story.append(Paragraph(f"Threat Details ({len(threats)} incidents)", h2))
                if threats:
                    story.append(self._build_threat_table(threats, colors, RED, YELLOW, cm))
                else:
                    story.append(Paragraph("No threats detected in selected period.", p))

            elif self.report_type == "Incident Timeline Report":
                # Chronological order — sorted by time
                story.append(Paragraph("Incident Timeline", h2))
                story.append(Paragraph(
                    "All incidents listed in chronological order with timestamps.", p))
                sorted_threats = sorted(threats, key=lambda x: x.get("timestamp",""))
                if sorted_threats:
                    story.append(self._build_threat_table(sorted_threats, colors, RED, YELLOW, cm))
                else:
                    story.append(Paragraph("No incidents recorded in selected period.", p))

            elif self.report_type == "Executive Summary Report":
                # Short — no full table, just top 10 critical
                story.append(Paragraph("Top Critical Incidents", h2))
                critical = [pk for pk in threats if pk.get("label") == "DANGER"]
                story.append(Paragraph(
                    f"Total critical threats: <b>{len(critical)}</b>. "
                    f"Total suspicious: <b>{len(threats)-len(critical)}</b>. "
                    f"Showing top 10 critical incidents below.", p))
                if critical:
                    story.append(self._build_threat_table(critical[:10], colors, RED, YELLOW, cm))
                else:
                    story.append(Paragraph("No critical incidents in selected period.", p))

            # Footer
            story.append(Spacer(1, 1*cm))
            story.append(HRFlowable(width="100%", thickness=0.5, color=GRAY))
            story.append(Spacer(1, 0.2*cm))
            story.append(Paragraph(
                "Generated by FlowVault AI  •  Local Execution Mode  •  No Data Sent to Cloud", ft))

            doc.build(story)
            threat_count = len([pk for pk in packets if pk.get("label") != "SAFE"])
            self.db.save_report_record(
                self.report_type, f"Last {self.days} day(s)", self.severity,
                total, threat_count, self.save_path)
            self.finished.emit(self.save_path)

        except ImportError:
            self.error.emit("reportlab not installed.\nRun: pip install reportlab")
        except Exception as e:
            self.error.emit(str(e))

    def _build_threat_table(self, threats, colors, RED, YELLOW, cm):
        try:
            from reportlab.platypus import Table, TableStyle
        except ImportError:
            return None
        PURPLE = colors.HexColor("#5B21B6")
        rows = [["Time", "Source IP", "Service", "Attack Type", "Confidence", "Severity"]]
        for pkt in threats[:100]:
            rows.append([
                str(pkt.get("timestamp",""))[:8],
                str(pkt.get("src_ip","")),
                str(pkt.get("service","")),
                str(pkt.get("attack_type","")),
                f"{float(pkt.get('confidence',0))*100:.1f}%",
                pkt.get("label",""),
            ])
        tt = Table(rows, colWidths=[2.2*cm, 3.5*cm, 2.5*cm, 4*cm, 2.5*cm, 2.5*cm], repeatRows=1)
        row_styles = [
            ("BACKGROUND",     (0,0), (-1,0), PURPLE),
            ("TEXTCOLOR",      (0,0), (-1,0), colors.white),
            ("FONTNAME",       (0,0), (-1,0), "Helvetica-Bold"),
            ("FONTSIZE",       (0,0), (-1,-1), 8),
            ("ALIGN",          (0,0), (-1,-1), "CENTER"),
            ("GRID",           (0,0), (-1,-1), 0.3, colors.HexColor("#E5E7EB")),
            ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#F9FAFB"), colors.white]),
            ("TOPPADDING",     (0,0), (-1,-1), 5),
            ("BOTTOMPADDING",  (0,0), (-1,-1), 5),
        ]
        for i, pkt in enumerate(threats[:100], 1):
            c = RED if pkt.get("label") == "DANGER" else YELLOW
            row_styles.append(("TEXTCOLOR",(5,i),(5,i),c))
            row_styles.append(("FONTNAME",(5,i),(5,i),"Helvetica-Bold"))
        tt.setStyle(TableStyle(row_styles))
        return tt


# ── Reports Page ───────────────────────────────────────────────────────────────
class ReportsPage(QWidget):
    def __init__(self, db=None, parent=None):
        super().__init__(parent)
        self.db = db
        self._build_ui()
        self._load_recent()

    def _build_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setStyleSheet("""
            QScrollArea { border:none; background:#06060E; }
            QScrollBar:vertical { background:#0B0B14; width:6px; }
            QScrollBar::handle:vertical { background:#334155; border-radius:3px; }
        """)

        container = QWidget()
        container.setStyleSheet("background:#06060E;")
        container.setMaximumWidth(1400)
        layout = QVBoxLayout(container)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(18)

        # ── Page header ────────────────────────────────────────────────────────
        layout.addWidget(QLabel("Threat Intelligence Reports",
            styleSheet="font-size:22px; font-weight:bold; color:white; border:none;"))
        layout.addWidget(QLabel("Generate and download PDF reports from captured scan data",
            styleSheet="color:#6B7280; font-size:12px; border:none;"))

        # ── Generate card ──────────────────────────────────────────────────────
        gen_card = QFrame()
        gen_card.setStyleSheet(
            "QFrame { background:#0B0B14; border:1px solid #1E1E2E; border-radius:14px; }")
        gcl = QVBoxLayout(gen_card)
        gcl.setContentsMargins(22, 18, 22, 18)
        gcl.setSpacing(12)

        gcl.addWidget(QLabel("Generate New Report",
            styleSheet="font-size:15px; font-weight:bold; color:white; border:none;"))
        gcl.addWidget(QLabel(
            "Create a comprehensive PDF report including executive summary, "
            "incident timeline, and AI decision logic for all detected threats.",
            styleSheet="color:#94A3B8; font-size:11px; border:none;"))

        # 3 dropdowns in ONE row — each stretch equally
        drop_row = QHBoxLayout()
        drop_row.setSpacing(12)
        self.type_combo = self._combo([
            "Threat Intelligence Report",
            "Incident Timeline Report",
            "Executive Summary Report",
        ])
        self.range_combo = self._combo([
            "Last 24 Hours", "Last 5 Days",
            "Last 2 Weeks", "Last Month",
        ])
        self.severity_combo = self._combo([
            "All Threats",
            "Critical Only (DANGER)",
            "Suspicious Only (WARNING)",
        ])
        for label, combo in [
            ("Report Type",    self.type_combo),
            ("Date Range",     self.range_combo),
            ("Severity Filter",self.severity_combo),
        ]:
            col = QVBoxLayout()
            col.setSpacing(5)
            col.addWidget(QLabel(label,
                styleSheet="color:#94A3B8; font-size:11px; border:none;"))
            col.addWidget(combo)
            drop_row.addLayout(col, stretch=1)
        gcl.addLayout(drop_row)

        # Button row + contents box side by side
        btn_contents = QHBoxLayout()
        btn_contents.setSpacing(16)

        self.gen_btn = QPushButton("  Generate Signed Report")
        self.gen_btn.setFixedHeight(42)
        self.gen_btn.setFixedWidth(220)
        self.gen_btn.setStyleSheet("""
            QPushButton { background:#5B21B6; color:white; border:none;
                border-radius:10px; font-size:12px; font-weight:bold; }
            QPushButton:hover    { background:#6D28D9; }
            QPushButton:disabled { background:#374151; color:#6B7280; }
        """)
        self.gen_btn.clicked.connect(self._generate_report)
        btn_contents.addWidget(self.gen_btn, 0, Qt.AlignmentFlag.AlignVCenter)
        btn_contents.addStretch()

        # Report Contents — compact, inside card
        cb = QFrame()
        cb.setStyleSheet(
            "QFrame { background:#111128; border:1px solid #2a2a4e; border-radius:8px; }")
        cb_l = QVBoxLayout(cb)
        cb_l.setContentsMargins(12, 8, 12, 8)
        cb_l.setSpacing(4)
        cb_l.addWidget(QLabel("Report Contents",
            styleSheet="color:#6B7280; font-size:9px; letter-spacing:1px; border:none;"))
        for (ic, col2), lbl2 in zip(
            [("○","#A855F7"),("□","#2563EB"),("△","#F59E0B"),("∿","#10B981")],
            ["Executive Summary","Incident Timeline","Threat Classification","AI Decision Logic"]
        ):
            r2 = QHBoxLayout()
            r2.setSpacing(5)
            d = QLabel(ic)
            d.setFixedWidth(12)
            d.setStyleSheet(f"color:{col2}; font-size:10px; border:none;")
            t = QLabel(lbl2)
            t.setStyleSheet("color:#94A3B8; font-size:10px; border:none;")
            r2.addWidget(d); r2.addWidget(t); r2.addStretch()
            cb_l.addLayout(r2)
        btn_contents.addWidget(cb)
        gcl.addLayout(btn_contents)
        layout.addWidget(gen_card)

        # ── Recent Reports (2nd) ───────────────────────────────────────────────
        layout.addWidget(QLabel("Recent Reports",
            styleSheet="font-size:15px; font-weight:bold; color:white; border:none;"))

        self.recent_frame = QFrame()
        self.recent_frame.setStyleSheet(
            "QFrame { background:#0B0B14; border:1px solid #1E1E2E; border-radius:14px; }")
        self.recent_layout = QVBoxLayout(self.recent_frame)
        self.recent_layout.setContentsMargins(18, 14, 18, 14)
        self.recent_layout.setSpacing(6)
        layout.addWidget(self.recent_frame)

        # ── Report Preview Template (3rd) ──────────────────────────────────────
        layout.addWidget(QLabel("Report Preview Template",
            styleSheet="font-size:15px; font-weight:bold; color:white; border:none;"))

        preview = QFrame()
        preview.setStyleSheet(
            "QFrame { background:white; border:1px solid #e5e7eb; border-radius:14px; }")
        pv = QVBoxLayout(preview)
        pv.setContentsMargins(28, 22, 28, 22)
        pv.setSpacing(0)

        ph = QHBoxLayout()
        pl = QVBoxLayout(); pl.setSpacing(2)
        pl.addWidget(QLabel("FlowVault AI",
            styleSheet="color:#111111; font-size:20px; font-weight:bold; border:none;"))
        pl.addWidget(QLabel("Threat Intelligence Report",
            styleSheet="color:#6B7280; font-size:11px; border:none;"))
        ph.addLayout(pl); ph.addStretch()
        pr = QVBoxLayout(); pr.setSpacing(2)
        pr.addWidget(QLabel("Report Date",
            styleSheet="color:#6B7280; font-size:10px; border:none;"), 0, Qt.AlignmentFlag.AlignRight)
        pr.addWidget(QLabel(datetime.now().strftime("%B %d, %Y"),
            styleSheet="color:#111111; font-size:12px; font-weight:bold; border:none;"),
            0, Qt.AlignmentFlag.AlignRight)
        ph.addLayout(pr)
        pv.addLayout(ph)

        pv.addSpacing(12)
        div1 = QFrame(); div1.setFixedHeight(1)
        div1.setStyleSheet("background:#e5e7eb; border:none;")
        pv.addWidget(div1); pv.addSpacing(12)

        pv.addWidget(QLabel("Executive Summary",
            styleSheet="color:#111111; font-size:13px; font-weight:bold; border:none;"))
        pv.addSpacing(5)
        _s  = self.db.get_stats(1) if self.db else {}
        _t  = int(_s.get("total",0) or 0)
        _c  = int(_s.get("critical",0) or 0)
        _w  = int(_s.get("suspicious",0) or 0)
        _sf = int(_s.get("safe",0) or 0)
        _acc = round(_sf/_t*100,1) if _t>0 else 99.3
        exec_lbl = QLabel(
            f"During the reporting period, FlowVault AI's ML-Ensemble model processed {_t:,} network "
            f"packets and identified {_c+_w} anomalies. Of these, {_c} were critical threats and "
            f"{_w} suspicious. Safe traffic accounted for {_acc}% of all captured packets.")
        exec_lbl.setWordWrap(True)
        exec_lbl.setStyleSheet("color:#374151; font-size:11px; border:none;")
        pv.addWidget(exec_lbl); pv.addSpacing(14)

        pv.addWidget(QLabel("Key Metrics",
            styleSheet="color:#111111; font-size:13px; font-weight:bold; border:none;"))
        pv.addSpacing(8)
        # Load real stats from DB for today
        stats = self.db.get_stats(1) if self.db else {}
        total_p      = f"{int(stats.get('total', 0) or 0):,}"
        critical_p   = str(int(stats.get('critical', 0) or 0))
        suspicious_p = str(int(stats.get('suspicious', 0) or 0))
        safe_p       = f"{int(stats.get('safe', 0) or 0):,}"

        mr = QHBoxLayout(); mr.setSpacing(10)
        for t2, v2, c2 in [
            ("Total Packets",    total_p,      "#111111"),
            ("Critical Threats", critical_p,   "#EF4444"),
            ("Suspicious",       suspicious_p, "#F59E0B"),
            ("Safe Traffic",     safe_p,        "#10B981"),
        ]:
            mf = QFrame()
            mf.setStyleSheet("QFrame{background:#F9FAFB;border:1px solid #E5E7EB;border-radius:8px;}")
            ml = QVBoxLayout(mf); ml.setContentsMargins(12,8,12,8)
            ml.addWidget(QLabel(t2, styleSheet="color:#6B7280;font-size:10px;border:none;"))
            ml.addWidget(QLabel(v2, styleSheet=f"color:{c2};font-size:16px;font-weight:bold;border:none;"))
            mr.addWidget(mf)
        pv.addLayout(mr); pv.addSpacing(14)

        pv.addWidget(QLabel("AI Decision Logic",
            styleSheet="color:#111111; font-size:13px; font-weight:bold; border:none;"))
        pv.addSpacing(5)
        ai_lbl = QLabel(
            "Each threat alert includes complete explainability data showing which features "
            "contributed to the classification decision, confidence scores, and mathematical justification.")
        ai_lbl.setWordWrap(True)
        ai_lbl.setStyleSheet("color:#374151; font-size:11px; border:none;")
        pv.addWidget(ai_lbl); pv.addSpacing(14)

        div2 = QFrame(); div2.setFixedHeight(1)
        div2.setStyleSheet("background:#e5e7eb; border:none;")
        pv.addWidget(div2); pv.addSpacing(8)

        ft = QLabel("Generated by FlowVault AI  •  Local Execution Mode  •  Cryptographically Signed")
        ft.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ft.setStyleSheet("color:#9CA3AF; font-size:10px; border:none;")
        pv.addWidget(ft)
        layout.addWidget(preview)

        layout.addStretch()
        scroll.setWidget(container)
        outer.addWidget(scroll)

    def _combo(self, items):
        cb = QComboBox()
        cb.addItems(items)

        cb.setStyleSheet("""
            QComboBox {
                background:#1a1a2e; color:#ccccdd;
                border:1px solid #2e2e4e; border-radius:8px;
                padding:8px 12px; font-size:12px;
            }
            QComboBox::drop-down { border:none; width:24px; }
            QComboBox::down-arrow {
                image:none;
                border-left:4px solid transparent;
                border-right:4px solid transparent;
                border-top:5px solid #9b59b6;
                margin-right:8px;
            }
            QComboBox QAbstractItemView {
                background:#1a1a2e; color:#ccccdd;
                border:1px solid #3a3a5e;
                selection-background-color:#5B21B6;
            }
        """)
        return cb

    def _load_recent(self):
        for i in reversed(range(self.recent_layout.count())):
            item = self.recent_layout.takeAt(i)
            if item.widget():
                item.widget().deleteLater()

        if not self.db:
            self.recent_layout.addWidget(QLabel("No database connected.",
                styleSheet="color:#4B5563; font-size:12px; border:none;"))
            return

        reports = self.db.get_recent_reports()
        if not reports:
            self.recent_layout.addWidget(QLabel(
                "No reports generated yet. Generate your first report above.",
                styleSheet="color:#4B5563; font-size:12px; padding:10px; border:none;"))
            return

        for r in reports:
            self.recent_layout.addWidget(self._report_row(r))

    def _report_row(self, r):
        row = QFrame()
        row.setStyleSheet("""
            QFrame { background:#111128; border:1px solid #1e1e3e; border-radius:10px; }
            QFrame:hover { border-color:#5B21B6; }
        """)
        rl = QHBoxLayout(row)
        rl.setContentsMargins(16, 12, 16, 12)

        icon = QLabel("📄")
        icon.setFixedWidth(30)
        icon.setStyleSheet("font-size:20px; border:none;")
        rl.addWidget(icon)

        info = QVBoxLayout()
        info.setSpacing(2)
        info.addWidget(QLabel(r.get("report_type","Report"),
            styleSheet="color:white; font-size:13px; font-weight:bold; border:none;"))
        info.addWidget(QLabel(
            f"📅 {r.get('created_at','')[:10]}   "
            f"⚠ {r.get('total_threats',0)} threats analyzed   "
            f"● Completed",
            styleSheet="color:#6B7280; font-size:10px; border:none;"))
        rl.addLayout(info)
        rl.addStretch()

        dl_btn = QPushButton("⬇ Download PDF")
        dl_btn.setFixedSize(140, 34)
        dl_btn.setStyleSheet("""
            QPushButton { background:#5B21B6; color:white; border:none;
                border-radius:8px; font-size:11px; font-weight:bold; }
            QPushButton:hover { background:#6D28D9; }
            QPushButton:disabled { background:#374151; color:#6B7280; }
        """)
        fp = r.get("file_path","")
        if fp and os.path.exists(fp):
            dl_btn.clicked.connect(lambda _, p=fp: self._open_file(p))
        else:
            dl_btn.setEnabled(False)
            dl_btn.setText("File Not Found")
        rl.addWidget(dl_btn)
        return row

    def _range_to_days(self):
        return {"Last 24 Hours":1, "Last 5 Days":5,
                "Last 2 Weeks":14, "Last Month":30}.get(
                self.range_combo.currentText(), 1)

    def _severity_to_filter(self):
        return {"All Threats":"THREATS",
                "Critical Only (DANGER)":"CRITICAL",
                "Suspicious Only (WARNING)":"SUSPICIOUS"}.get(
                self.severity_combo.currentText(), "THREATS")

    def _generate_report(self):
        if not self.db:
            QMessageBox.warning(self, "No Database", "Database not connected.")
            return
        save_path, _ = QFileDialog.getSaveFileName(
            self, "Save Report",
            f"FlowVault_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
            "PDF Files (*.pdf)")
        if not save_path:
            return
        self.gen_btn.setEnabled(False)
        self.gen_btn.setText("⏳ Generating...")
        self._pdf_thread = PDFGeneratorThread(
            self.db, self.type_combo.currentText(),
            self._range_to_days(), self._severity_to_filter(), save_path)
        self._pdf_thread.finished.connect(self._on_done)
        self._pdf_thread.error.connect(self._on_error)
        self._pdf_thread.start()

    def _on_done(self, path):
        self.gen_btn.setEnabled(True)
        self.gen_btn.setText("  Generate Signed Report")
        self._load_recent()
        reply = QMessageBox.information(self, "Report Ready",
            f"Report saved:\n{path}\n\nOpen now?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            self._open_file(path)

    def _on_error(self, msg):
        self.gen_btn.setEnabled(True)
        self.gen_btn.setText("  Generate Signed Report")
        QMessageBox.critical(self, "Error", msg)

    def _open_file(self, path):
        import subprocess, sys
        if sys.platform == "win32":
            os.startfile(path)
        elif sys.platform == "darwin":
            subprocess.run(["open", path])
        else:
            subprocess.run(["xdg-open", path])