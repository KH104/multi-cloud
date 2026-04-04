import json
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, List

from app.common.logging_utils import get_logger
from config.settings import settings

logger = get_logger(__name__)


class StorageHandler:
    def __init__(self, sqlite_path: str = settings.sqlite_path) -> None:
        self.sqlite_path = sqlite_path
        Path(self.sqlite_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_storage()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.sqlite_path)

    def _init_storage(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS transactions (
                    transaction_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    amount REAL NOT NULL,
                    location TEXT,
                    previous_location TEXT,
                    merchant_category TEXT,
                    device_id TEXT,
                    event_timestamp TEXT NOT NULL,
                    processed_timestamp TEXT NOT NULL,
                    risk_score INTEGER NOT NULL,
                    is_fraud INTEGER NOT NULL,
                    triggered_rules TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS fraud_alerts (
                    alert_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    transaction_id TEXT NOT NULL,
                    user_id TEXT NOT NULL,
                    risk_score INTEGER NOT NULL,
                    triggered_rules TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def _append_jsonl(self, path: str, payload: Dict) -> None:
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(payload) + "\n")

    def save_processed_transaction(self, event: Dict) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO transactions (
                    transaction_id, user_id, amount, location, previous_location,
                    merchant_category, device_id, event_timestamp, processed_timestamp,
                    risk_score, is_fraud, triggered_rules
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event["transaction_id"],
                    event["user_id"],
                    float(event["amount"]),
                    event.get("location"),
                    event.get("previous_location"),
                    event.get("merchant_category"),
                    event.get("device_id"),
                    event["timestamp"],
                    event["processed_timestamp"],
                    int(event["risk_score"]),
                    1 if event["is_fraud"] else 0,
                    json.dumps(event["triggered_rules"]),
                ),
            )
            conn.commit()

        self._append_jsonl(settings.all_transactions_log_path, event)

    def save_fraud_alert(self, event: Dict) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO fraud_alerts (
                    transaction_id, user_id, risk_score, triggered_rules, created_at
                ) VALUES (?, ?, ?, ?, ?)
                """,
                (
                    event["transaction_id"],
                    event["user_id"],
                    int(event["risk_score"]),
                    json.dumps(event["triggered_rules"]),
                    event["processed_timestamp"],
                ),
            )
            conn.commit()

        self._append_jsonl(settings.fraud_alerts_log_path, event)

    def fetch_recent_user_transactions_count(self, user_id: str, within_seconds: int = 60) -> int:
        now = datetime.now(timezone.utc)
        window_start = now - timedelta(seconds=within_seconds)

        with self._connect() as conn:
            cursor = conn.execute(
                """
                SELECT COUNT(*)
                FROM transactions
                WHERE user_id = ?
                  AND event_timestamp >= ?
                """,
                (user_id, window_start.isoformat()),
            )
            row = cursor.fetchone()

        return int(row[0]) if row else 0

    def recent_alerts(self, limit: int = 20) -> List[Dict]:
        with self._connect() as conn:
            cursor = conn.execute(
                """
                SELECT transaction_id, user_id, risk_score, triggered_rules, created_at
                FROM fraud_alerts
                ORDER BY alert_id DESC
                LIMIT ?
                """,
                (limit,),
            )
            rows = cursor.fetchall()

        alerts: List[Dict] = []
        for transaction_id, user_id, risk_score, triggered_rules, created_at in rows:
            alerts.append(
                {
                    "transaction_id": transaction_id,
                    "user_id": user_id,
                    "risk_score": risk_score,
                    "triggered_rules": json.loads(triggered_rules),
                    "created_at": created_at,
                }
            )
        return alerts

    def summary_counts(self) -> Dict:
        with self._connect() as conn:
            total_tx = conn.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
            total_fraud = conn.execute("SELECT COUNT(*) FROM fraud_alerts").fetchone()[0]
        return {"total_transactions": total_tx, "fraud_alerts": total_fraud}
