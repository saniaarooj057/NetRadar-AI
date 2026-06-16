"""
backend/alerts.py — Alert manager: beep + log file (popup handled by dashboard)
Fires on DANGER only, with a per-IP cooldown so demos don't spam.
"""

import os
import time
import csv

try:
    import winsound
    def _beep():
        winsound.Beep(1000, 400)   # 1000 Hz, 0.4 sec
except Exception:
    def _beep():
        print("\a", end="")        # fallback bell


_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALERT_LOG = os.path.join(_BASE_DIR, "data", "alerts.csv")


class AlertManager:
    def __init__(self, cooldown_sec: int = 10):
        self.cooldown = cooldown_sec
        self._last = {}     # src_ip -> last alert time
        os.makedirs(os.path.dirname(ALERT_LOG), exist_ok=True)
        if not os.path.exists(ALERT_LOG):
            with open(ALERT_LOG, "w", newline="") as f:
                csv.writer(f).writerow(
                    ["timestamp", "src_ip", "dst_ip", "service", "attack_type", "confidence"])

    def handle(self, record: dict) -> bool:
        """Returns True if a NEW alert fired (so the GUI can show a popup)."""
        if record.get("label") != "DANGER":
            return False
        self._log(record)                      # always log every DANGER
        src = record.get("src_ip", "unknown")
        now = time.time()
        if now - self._last.get(src, 0) < self.cooldown:
            return False                       # too soon — no beep/popup
        self._last[src] = now
        _beep()
        return True

    def _log(self, record: dict):
        try:
            with open(ALERT_LOG, "a", newline="") as f:
                csv.writer(f).writerow([
                    record.get("timestamp", ""),
                    record.get("src_ip", ""),
                    record.get("dst_ip", ""),
                    record.get("service", ""),
                    record.get("attack_type", ""),
                    record.get("confidence", ""),
                ])
        except Exception as e:
            print(f"[Alert] log error: {e}")