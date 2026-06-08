"""
backend/database.py — SQLite database manager
Stores all captured packets, sessions, and generated reports
"""

import sqlite3
import os
import time
from datetime import datetime, timedelta


DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "flowvault.db")


def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create all tables if they don't exist."""
    conn = get_connection()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            started_at  TEXT NOT NULL,
            ended_at    TEXT,
            total_packets INTEGER DEFAULT 0,
            threats     INTEGER DEFAULT 0,
            interface   TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS packets (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id  INTEGER,
            timestamp   TEXT NOT NULL,
            src_ip      TEXT,
            dst_ip      TEXT,
            src_port    INTEGER,
            dst_port    INTEGER,
            protocol    TEXT,
            service     TEXT,
            size        INTEGER,
            label       TEXT,
            confidence  REAL,
            attack_type TEXT,
            FOREIGN KEY (session_id) REFERENCES sessions(id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at   TEXT NOT NULL,
            report_type  TEXT,
            date_range   TEXT,
            severity     TEXT,
            total_packets INTEGER,
            total_threats INTEGER,
            file_path    TEXT
        )
    """)

    # Index for fast date queries
    c.execute("CREATE INDEX IF NOT EXISTS idx_packets_timestamp ON packets(timestamp)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_packets_label     ON packets(label)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_packets_session   ON packets(session_id)")

    conn.commit()
    conn.close()
    print(f"[DB] Initialized at {DB_PATH}")


class DatabaseManager:
    def __init__(self):
        init_db()
        self.conn       = get_connection()
        self.session_id = None
        self._batch     = []
        self._batch_size = 50   # write every 50 packets

    # ── Session management ─────────────────────────────────────────────────────
    def start_session(self, interface=None):
        c = self.conn.cursor()
        c.execute(
            "INSERT INTO sessions (started_at, interface) VALUES (?, ?)",
            (datetime.now().isoformat(), interface or "default")
        )
        self.conn.commit()
        self.session_id = c.lastrowid
        print(f"[DB] Session started: id={self.session_id}")
        return self.session_id

    def end_session(self):
        if not self.session_id:
            return
        self._flush_batch()
        c = self.conn.cursor()
        c.execute(
            "UPDATE sessions SET ended_at=?, total_packets="
            "(SELECT COUNT(*) FROM packets WHERE session_id=?),"
            "threats=(SELECT COUNT(*) FROM packets WHERE session_id=? AND label!='SAFE')"
            " WHERE id=?",
            (datetime.now().isoformat(),
             self.session_id, self.session_id, self.session_id)
        )
        self.conn.commit()
        print(f"[DB] Session ended: id={self.session_id}")

    # ── Packet saving ──────────────────────────────────────────────────────────
    def save_packet(self, pkt: dict):
        if not self.session_id:
            return
        self._batch.append((
            self.session_id,
            pkt.get("timestamp", datetime.now().strftime("%H:%M:%S")),
            pkt.get("src_ip", ""),
            pkt.get("dst_ip", ""),
            pkt.get("src_port", 0),
            pkt.get("dst_port", 0),
            pkt.get("protocol", ""),
            pkt.get("service", ""),
            pkt.get("size", 0),
            pkt.get("label", "SAFE"),
            pkt.get("confidence", 0.0),
            pkt.get("attack_type", "BENIGN"),
        ))
        if len(self._batch) >= self._batch_size:
            self._flush_batch()

    def _flush_batch(self):
        if not self._batch:
            return
        c = self.conn.cursor()
        c.executemany("""
            INSERT INTO packets
            (session_id, timestamp, src_ip, dst_ip, src_port, dst_port,
             protocol, service, size, label, confidence, attack_type)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
        """, self._batch)
        self.conn.commit()
        self._batch.clear()

    # ── Query helpers ──────────────────────────────────────────────────────────
    def get_packets(self, days: int = 1, label_filter: str = "ALL") -> list:
        """Get packets from last N days, optionally filtered by label."""
        self._flush_batch()
        since = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
        c = self.conn.cursor()
        if label_filter == "ALL":
            c.execute(
                "SELECT * FROM packets WHERE DATE(timestamp) >= ? ORDER BY id DESC LIMIT 10000",
                (since,)
            )
        elif label_filter == "THREATS":
            c.execute(
                "SELECT * FROM packets WHERE DATE(timestamp) >= ? AND label != 'SAFE'"
                " ORDER BY id DESC LIMIT 10000",
                (since,)
            )
        elif label_filter == "CRITICAL":
            c.execute(
                "SELECT * FROM packets WHERE DATE(timestamp) >= ? AND label = 'DANGER'"
                " ORDER BY id DESC LIMIT 10000",
                (since,)
            )
        elif label_filter == "SUSPICIOUS":
            c.execute(
                "SELECT * FROM packets WHERE DATE(timestamp) >= ? AND label = 'WARNING'"
                " ORDER BY id DESC LIMIT 10000",
                (since,)
            )
        return [dict(row) for row in c.fetchall()]

    def get_stats(self, days: int = 1) -> dict:
        self._flush_batch()
        since = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
        c = self.conn.cursor()
        c.execute(
            "SELECT COUNT(*) as total,"
            " SUM(CASE WHEN label='DANGER'  THEN 1 ELSE 0 END) as critical,"
            " SUM(CASE WHEN label='WARNING' THEN 1 ELSE 0 END) as suspicious,"
            " SUM(CASE WHEN label='SAFE'    THEN 1 ELSE 0 END) as safe"
            " FROM packets WHERE DATE(timestamp) >= ?",
            (since,)
        )
        row = c.fetchone()
        return dict(row) if row else {"total": 0, "critical": 0, "suspicious": 0, "safe": 0}

    def get_recent_reports(self) -> list:
        c = self.conn.cursor()
        c.execute("SELECT * FROM reports ORDER BY id DESC LIMIT 10")
        return [dict(row) for row in c.fetchall()]

    def save_report_record(self, report_type, date_range, severity, total_packets, total_threats, file_path):
        c = self.conn.cursor()
        c.execute("""
            INSERT INTO reports (created_at, report_type, date_range, severity, total_packets, total_threats, file_path)
            VALUES (?,?,?,?,?,?,?)
        """, (datetime.now().isoformat(), report_type, date_range, severity,
              total_packets, total_threats, file_path))
        self.conn.commit()
        return c.lastrowid

    def close(self):
        self._flush_batch()
        self.conn.close()