"""
backend/sniffer.py  (final)
- Embedded model auto-loads at startup
- Live Scapy capture on a QThread
- 11 CIC-IDS features in EXACT training order (Flow Duration is 2nd)
- Prediction runs when a flow COMPLETES (FIN/RST) or goes idle
- Skips too-small flows (1 packet / zero duration) the model never trained on
- pause()/resume() for the Sensor page; 'features' included in each record
Windows: run as Administrator + install Npcap (https://npcap.com)
"""

import os
import sys
import time
import threading
import numpy as np
from PyQt6.QtCore import QThread, pyqtSignal

# ── Embedded model paths (work in dev AND in a PyInstaller build) ─────────────
_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def resource_path(rel: str) -> str:
    base = getattr(sys, "_MEIPASS", _BASE_DIR)
    return os.path.join(base, rel)

MODEL_PATH   = resource_path(os.path.join("models", "model1_dt_80_20.pkl"))
ENCODER_PATH = resource_path(os.path.join("models", "label_encoder_model1.pkl"))

PORT_SERVICE_MAP = {
    80: "HTTP", 443: "HTTPS", 21: "FTP", 22: "SSH", 25: "SMTP", 53: "DNS",
    110: "POP3", 143: "IMAP", 3389: "RDP", 3306: "MySQL", 8080: "HTTP-ALT",
}

def get_service(port: int) -> str:
    return PORT_SERVICE_MAP.get(port, "OTHER")


# ── Flow tracker ──────────────────────────────────────────────────────────────
class FlowTracker:
    IDLE_TIMEOUT = 15.0   # seconds: idle flow treated as complete

    def __init__(self):
        self.flows = {}

    def update(self, key, direction, ts, ip_len, meta):
        f = self.flows.get(key)
        if f is None:
            f = {
                "start_time": ts, "last_time": ts,
                "dst_port": meta["dst_port"], "proto": meta["proto"],
                "src_ip": meta["src_ip"], "dst_ip": meta["dst_ip"],
                "src_port": meta["src_port"],
                "fwd_count": 0, "bwd_count": 0,
                "fwd_bytes": 0, "bwd_bytes": 0,
                "sizes": [], "finished": False,
            }
            self.flows[key] = f
        f["last_time"] = ts
        f["sizes"].append(ip_len)
        if direction == "fwd":
            f["fwd_count"] += 1
            f["fwd_bytes"] += ip_len
        else:
            f["bwd_count"] += 1
            f["bwd_bytes"] += ip_len
        return f

    def features(self, f) -> list:
        """11 features in the EXACT training order (Flow Duration is 2nd)."""
        total_fwd, total_bwd = f["fwd_count"], f["bwd_count"]
        fwd_len,   bwd_len   = f["fwd_bytes"], f["bwd_bytes"]
        total_pkts  = total_fwd + total_bwd
        total_bytes = fwd_len + bwd_len

        duration_us = (f["last_time"] - f["start_time"]) * 1_000_000.0
        dur_s = duration_us / 1_000_000.0
        flow_pps = total_pkts  / dur_s if dur_s > 0 else 0.0
        flow_bps = total_bytes / dur_s if dur_s > 0 else 0.0

        sizes = f["sizes"]
        pkt_mean = float(np.mean(sizes)) if sizes else 0.0
        pkt_std  = float(np.std(sizes)) if len(sizes) > 1 else 0.0
        avg_size = total_bytes / total_pkts if total_pkts else 0.0

        return [
            float(f["dst_port"]),   # 1.  Destination Port
            float(duration_us),     # 2.  Flow Duration
            float(total_fwd),       # 3.  Total Fwd Packets
            float(total_bwd),       # 4.  Total Backward Packets
            float(fwd_len),         # 5.  Total Length of Fwd Packets
            float(bwd_len),         # 6.  Total Length of Bwd Packets
            float(flow_pps),        # 7.  Flow Packets/s
            float(flow_bps),        # 8.  Flow Bytes/s
            float(pkt_mean),        # 9.  Packet Length Mean
            float(pkt_std),         # 10. Packet Length Std
            float(avg_size),        # 11. Average Packet Size
        ]


# ── ML model wrapper ──────────────────────────────────────────────────────────
class MLModel:
    def __init__(self):
        self.model = None
        self.encoder = None
        self.loaded = False
        self._load()

    def _load(self):
        try:
            import joblib
        except ImportError as e:
            print(f"[MLModel] joblib missing: {e}")
            return
        if not (os.path.exists(MODEL_PATH) and os.path.exists(ENCODER_PATH)):
            print("[MLModel] FATAL: model/encoder not found at:")
            print(f"  {MODEL_PATH}")
            print(f"  {ENCODER_PATH}")
            return
        try:
            self.model   = joblib.load(MODEL_PATH)
            self.encoder = joblib.load(ENCODER_PATH)
            self.loaded  = True
            print("[MLModel] Loaded model + encoder.")
            if hasattr(self.model, "feature_names_in_"):
                print("[MLModel] Training feature order:", list(self.model.feature_names_in_))
            print("[MLModel] Classes:", list(self.encoder.classes_))
        except Exception as e:
            print(f"[MLModel] Load error: {e}")
            self.loaded = False

    def load(self, model_path: str):
        """Optional manual override (kept so an old Settings page won't crash)."""
        try:
            import joblib
            self.model = joblib.load(model_path)
            enc = os.path.join(os.path.dirname(model_path), "label_encoder_model1.pkl")
            if os.path.exists(enc):
                self.encoder = joblib.load(enc)
            self.loaded = self.model is not None and self.encoder is not None
            return self.loaded
        except Exception as e:
            print(f"[MLModel] manual load error: {e}")
            return False

    def _severity(self, attack_type: str) -> str:
        a = attack_type.upper().strip()
        if a == "BENIGN":
            return "SAFE"
        if a == "PORTSCAN":                 # recon / probing
            return "WARNING"
        return "DANGER"                     # Brute Force, Bot, DoS, DDoS

    def predict(self, features: list):
        if not self.loaded:
            return None
        try:
            arr = np.array(features, dtype=float).reshape(1, -1)
            arr[~np.isfinite(arr)] = 0.0
            pred = self.model.predict(arr)[0]
            if hasattr(self.model, "predict_proba"):
                confidence = float(self.model.predict_proba(arr)[0].max())
            else:
                confidence = 1.0
            try:
                attack_type = str(self.encoder.inverse_transform([pred])[0])
            except Exception:
                attack_type = str(pred)
            return {
                "label": self._severity(attack_type),
                "confidence": round(confidence, 3),
                "attack_type": attack_type,
            }
        except Exception as e:
            print(f"[MLModel] predict error: {e}")
            return {"label": "SAFE", "confidence": 0.0, "attack_type": "ERROR"}


# ── Sniffer thread ──────────────────────────────────────────────────────────--
class SnifferThread(QThread):
    packet_captured = pyqtSignal(dict)   # emits one CLASSIFIED FLOW per signal
    stats_updated   = pyqtSignal(dict)
    error_occurred  = pyqtSignal(str)

    def __init__(self, model: MLModel, db=None, interface=None, parent=None):
        super().__init__(parent)
        self.model = model
        self.db = db
        self.interface = interface
        self.is_scanning = False
        self._running = True
        self._paused = False
        self._lock = threading.Lock()
        self._ft = FlowTracker()
        self._pps_buffer = []
        self._packets = 0
        self._analyzed = 0
        self._attacks = 0
        self._total_bytes = 0
        self._start_t = time.time()
        self._sweep_counter = 0

    def stop(self):
        self._running = False

    def pause(self):
        self._paused = True

    def resume(self):
        self._paused = False

    def set_interface(self, iface):
        self.interface = iface

    def run(self):
        from scapy.all import sniff, get_if_list
        if not self.model.loaded:
            self.error_occurred.emit("Model not loaded — cannot start detection.")
            return
        try:
            print("[Sniffer] Interfaces:", get_if_list())
        except Exception as e:
            print(f"[Sniffer] Interface list error: {e}")
        try:
            sniff(iface=self.interface, prn=self._on_packet, store=False,
                  stop_filter=lambda _: not self._running)
        except PermissionError:
            self.error_occurred.emit("PermissionError: Run as Administrator + install Npcap.")
        except OSError as e:
            self.error_occurred.emit(f"OSError: {e} — install Npcap (https://npcap.com)")
        except Exception as e:
            self.error_occurred.emit(f"Scapy error: {e}")
        for k in list(self._ft.flows.keys()):
            self._finalize(k)

    def _on_packet(self, pkt):
        from scapy.all import IP, TCP, UDP
        with self._lock:
            if not self._running or not self.is_scanning or self._paused:
                return
        try:
            if IP not in pkt:
                return
            src_ip, dst_ip = pkt[IP].src, pkt[IP].dst
            ip_len = int(pkt[IP].len)
            frame  = len(pkt)

            if TCP in pkt:
                proto = "TCP"
                sport, dport = int(pkt[TCP].sport), int(pkt[TCP].dport)
                flags = int(pkt[TCP].flags)
            elif UDP in pkt:
                proto = "UDP"
                sport, dport = int(pkt[UDP].sport), int(pkt[UDP].dport)
                flags = 0
            else:
                return

            now = time.time()
            fwd_key = (src_ip, dst_ip, sport, dport, proto)
            rev_key = (dst_ip, src_ip, dport, sport, proto)
            if rev_key in self._ft.flows:
                key, direction = rev_key, "bwd"
            else:
                key, direction = fwd_key, "fwd"

            meta = {"dst_port": dport, "proto": proto,
                    "src_ip": src_ip, "dst_ip": dst_ip, "src_port": sport}
            f = self._ft.update(key, direction, now, ip_len, meta)

            if proto == "TCP" and (flags & 0x01 or flags & 0x04):  # FIN/RST
                f["finished"] = True

            self._packets += 1
            self._total_bytes += frame
            self._pps_buffer.append(now)
            self._pps_buffer = [t for t in self._pps_buffer if now - t < 1.0]
            elapsed = now - self._start_t
            mbps = (self._total_bytes / (1024 * 1024)) / elapsed if elapsed > 0 else 0
            self.stats_updated.emit({
                "pps": len(self._pps_buffer),
                "bandwidth": round(mbps, 2),
                "total": self._packets,
                "analyzed": self._analyzed,
                "attacks": self._attacks,
            })

            if f["finished"]:
                self._finalize(key)

            self._sweep_counter += 1
            if self._sweep_counter >= 50:
                self._sweep(now)
                self._sweep_counter = 0

        except Exception as e:
            print(f"[Sniffer] dropped packet: {e}")

    def _sweep(self, now):
        stale = [k for k, v in self._ft.flows.items()
                 if now - v["last_time"] > FlowTracker.IDLE_TIMEOUT]
        for k in stale:
            self._finalize(k)

    def _finalize(self, key):
        f = self._ft.flows.pop(key, None)
        if not f:
            return
        # Skip too-small flows (1 packet / zero duration) — model never trained on these
        if (f["fwd_count"] + f["bwd_count"]) < 2 or f["last_time"] == f["start_time"]:
            return
        feats = self._ft.features(f)
        result = self.model.predict(feats)
        if result is None:
            self.error_occurred.emit("Model not loaded — stopping detection.")
            self._running = False
            return
        if result["label"] in ("WARNING", "DANGER"):
            self._attacks += 1
        self._analyzed += 1

        record = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "src_ip": f["src_ip"], "dst_ip": f["dst_ip"],
            "src_port": f["src_port"], "dst_port": f["dst_port"],
            "service": get_service(f["dst_port"]), "protocol": f["proto"],
            "size": f["fwd_bytes"] + f["bwd_bytes"],
            "fwd_packets": f["fwd_count"], "bwd_packets": f["bwd_count"],
            "features": feats,
            "label": result["label"], "confidence": result["confidence"],
            "attack_type": result["attack_type"],
        }
        if self.db:
            try:
                self.db.save_packet(record)
            except Exception as e:
                print(f"[Sniffer] db save error: {e}")
        self.packet_captured.emit(record)