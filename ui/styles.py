DARK_THEME = """
QMainWindow, QWidget {
    background-color: #0a0a0f;
    color: #e0e0e0;
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 13px;
}

/* Sidebar */
#sidebar {
    background-color: #0f0f1a;
    border-right: 1px solid #1e1e2e;
    min-width: 60px;
    max-width: 60px;
}

#sidebar QPushButton {
    background-color: transparent;
    border: none;
    color: #555577;
    font-size: 20px;
    padding: 14px 0px;
    border-radius: 0px;
    min-width: 60px;
    min-height: 50px;
}

#sidebar QPushButton:hover {
    background-color: #1a1a2e;
    color: #9b59b6;
}

#sidebar QPushButton:checked {
    background-color: #1a1a2e;
    color: #9b59b6;
    border-left: 3px solid #9b59b6;
}

/* Stat Cards */
#statCard {
    background-color: #0f0f1a;
    border: 1px solid #1e1e2e;
    border-radius: 10px;
    padding: 16px;
}

#statCard:hover {
    border: 1px solid #2e2e4e;
}

#cardTitle {
    color: #888899;
    font-size: 11px;
    font-weight: normal;
}

#cardValue {
    color: #ffffff;
    font-size: 26px;
    font-weight: bold;
}

#cardBadge {
    color: #27ae60;
    font-size: 11px;
}

/* Charts area */
#chartCard {
    background-color: #0f0f1a;
    border: 1px solid #1e1e2e;
    border-radius: 10px;
    padding: 16px;
}

#chartTitle {
    color: #ffffff;
    font-size: 15px;
    font-weight: bold;
}

#chartSubtitle {
    color: #9b59b6;
    font-size: 11px;
}

#ppsLabel {
    color: #9b59b6;
    font-size: 36px;
    font-weight: bold;
}

#ppsUnit {
    color: #555577;
    font-size: 12px;
}

#liveBadge {
    background-color: #1a2e1a;
    color: #27ae60;
    border: 1px solid #27ae60;
    border-radius: 12px;
    padding: 4px 12px;
    font-size: 11px;
}

/* Activity panel */
#activityCard {
    background-color: #0f0f1a;
    border: 1px solid #1e1e2e;
    border-radius: 10px;
    padding: 16px;
    min-width: 260px;
}

#activityTitle {
    color: #ffffff;
    font-size: 13px;
    font-weight: bold;
    margin-bottom: 8px;
}

#activityItem {
    color: #aaaacc;
    font-size: 11px;
    padding: 6px 0px;
    border-bottom: 1px solid #1a1a2a;
}

#activityTime {
    color: #444466;
    font-size: 10px;
}

/* Table */
QTableWidget {
    background-color: #0f0f1a;
    border: 1px solid #1e1e2e;
    border-radius: 8px;
    gridline-color: #1a1a2e;
    color: #ccccdd;
    font-size: 12px;
}

QTableWidget::item {
    padding: 8px 12px;
    border-bottom: 1px solid #1a1a2a;
}

QTableWidget::item:selected {
    background-color: #1e1e3e;
    color: #ffffff;
}

QHeaderView::section {
    background-color: #0a0a15;
    color: #666688;
    font-size: 11px;
    font-weight: bold;
    padding: 10px 12px;
    border: none;
    border-bottom: 1px solid #1e1e2e;
}

/* Status badges */
#badgeSafe {
    background-color: #0d2e1a;
    color: #27ae60;
    border: 1px solid #27ae60;
    border-radius: 10px;
    padding: 2px 10px;
    font-size: 11px;
    font-weight: bold;
}

#badgeWarning {
    background-color: #2e2200;
    color: #f39c12;
    border: 1px solid #f39c12;
    border-radius: 10px;
    padding: 2px 10px;
    font-size: 11px;
    font-weight: bold;
}

#badgeDanger {
    background-color: #2e0d0d;
    color: #e74c3c;
    border: 1px solid #e74c3c;
    border-radius: 10px;
    padding: 2px 10px;
    font-size: 11px;
    font-weight: bold;
}

/* Sensor page header cards */
#safeCard {
    background-color: #0d2e1a;
    border: 1px solid #27ae60;
    border-radius: 8px;
    padding: 12px 20px;
}

#suspiciousCard {
    background-color: #2e2200;
    border: 1px solid #f39c12;
    border-radius: 8px;
    padding: 12px 20px;
}

#dangerCard {
    background-color: #2e0d0d;
    border: 1px solid #e74c3c;
    border-radius: 8px;
    padding: 12px 20px;
}

#totalCard {
    background-color: #0f0f1a;
    border: 1px solid #1e1e2e;
    border-radius: 8px;
    padding: 12px 20px;
}

#packetCountLabel {
    font-size: 28px;
    font-weight: bold;
    color: #ffffff;
}

#packetTypeLabel {
    font-size: 11px;
    color: #888899;
}

/* Page title */
#pageTitle {
    color: #ffffff;
    font-size: 22px;
    font-weight: bold;
}

#pageSubtitle {
    color: #27ae60;
    font-size: 11px;
}

/* Confidence bar */
#confBar {
    background-color: #1a1a2e;
    border-radius: 4px;
    min-height: 8px;
    max-height: 8px;
}

#confFill {
    background-color: #9b59b6;
    border-radius: 4px;
    min-height: 8px;
    max-height: 8px;
}

/* Pause button */
#pauseBtn {
    background-color: #9b59b6;
    color: white;
    border: none;
    border-radius: 6px;
    padding: 6px 20px;
    font-weight: bold;
    font-size: 12px;
}

#pauseBtn:hover {
    background-color: #8e44ad;
}

/* Research Lab */
#researchCard {
    background-color: #0f0f1a;
    border: 1px solid #1e1e2e;
    border-radius: 10px;
    padding: 20px;
}

#deployedBadge {
    background-color: #1a1a0d;
    border: 1px solid #f39c12;
    border-radius: 8px;
    padding: 16px;
    margin-bottom: 12px;
}

#deployedTitle {
    color: #f39c12;
    font-size: 16px;
    font-weight: bold;
}

#checkItem {
    color: #ccccdd;
    font-size: 12px;
    padding: 3px 0px;
}

/* Confusion Matrix */
#cmTrue {
    background-color: #0d2e1a;
    border: 1px solid #1e4e2e;
    border-radius: 8px;
    padding: 20px;
}

#cmFalsePos {
    background-color: #2e1a0d;
    border: 1px solid #4e2e1e;
    border-radius: 8px;
    padding: 20px;
}

#cmFalseNeg {
    background-color: #2e2200;
    border: 1px solid #4e3e00;
    border-radius: 8px;
    padding: 20px;
}

#cmTrueNeg {
    background-color: #0d1a2e;
    border: 1px solid #1e2e4e;
    border-radius: 8px;
    padding: 20px;
}

#cmLabel {
    font-size: 11px;
    color: #888899;
}

#cmValue {
    font-size: 32px;
    font-weight: bold;
}

#cmDesc {
    font-size: 10px;
    color: #666677;
}

#metricCard {
    background-color: #0f0f1a;
    border: 1px solid #1e1e2e;
    border-radius: 8px;
    padding: 16px;
}

#metricLabel {
    color: #888899;
    font-size: 12px;
}

#metricValue {
    font-size: 28px;
    font-weight: bold;
    color: #9b59b6;
}

#metricDesc {
    color: #555566;
    font-size: 10px;
}

/* Phase notes */
#phaseCard {
    background-color: #0f0f1a;
    border: 1px solid #1e1e2e;
    border-radius: 8px;
    padding: 16px;
}

#phaseTitle {
    color: #ffffff;
    font-size: 13px;
    font-weight: bold;
    margin-bottom: 8px;
}

#phaseItem {
    color: #aaaacc;
    font-size: 11px;
    padding: 4px 0px;
}

#phaseLabel {
    color: #9b59b6;
    font-weight: bold;
}

/* ScrollBar */
QScrollBar:vertical {
    background: #0a0a0f;
    width: 6px;
    border-radius: 3px;
}

QScrollBar::handle:vertical {
    background: #2e2e4e;
    border-radius: 3px;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar:horizontal {
    height: 6px;
    background: #0a0a0f;
}

QScrollBar::handle:horizontal {
    background: #2e2e4e;
    border-radius: 3px;
}
"""