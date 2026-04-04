import threading
from datetime import datetime, timezone
from typing import Optional

from app.common.local_stream import Empty, LocalStream
from app.common.logging_utils import get_logger
from app.processing.fraud_detection import explain_score, score_transaction
from app.replication.cloud_replication import CloudReplicator
from app.storage.storage_handler import StorageHandler

logger = get_logger(__name__)


class StreamProcessor:
    def __init__(
        self,
        stream: LocalStream,
        storage: StorageHandler,
        replicator: CloudReplicator,
    ) -> None:
        self.stream = stream
        self.storage = storage
        self.replicator = replicator
        self._stop_event = threading.Event()

    def stop(self) -> None:
        self._stop_event.set()

    def process_one(self, transaction: dict) -> dict:
        recent_count = self.storage.fetch_recent_user_transactions_count(transaction["user_id"], 60)
        decision = score_transaction(transaction, recent_count)
        score, why = explain_score(decision)

        enriched_event = {
            **transaction,
            "risk_score": score,
            "triggered_rules": decision.triggered_rules,
            "is_fraud": decision.is_fraud,
            "processed_timestamp": datetime.now(timezone.utc).isoformat(),
        }

        logger.info(
            "incoming=%s amount=%s user=%s score=%s result=%s rules=%s",
            transaction["transaction_id"],
            transaction["amount"],
            transaction["user_id"],
            score,
            "FRAUD" if decision.is_fraud else "LEGIT",
            why,
        )

        self.storage.save_processed_transaction(enriched_event)
        if decision.is_fraud:
            self.storage.save_fraud_alert(enriched_event)

        self.replicator.replicate_event(enriched_event)
        return enriched_event

    def run_forever(self, timeout: Optional[float] = 1.0) -> None:
        logger.info("stream processor started")
        while not self._stop_event.is_set():
            try:
                event = self.stream.consume(timeout=timeout)
            except Empty:
                continue

            try:
                self.process_one(event)
            finally:
                self.stream.task_done()

        logger.info("stream processor stopped")
