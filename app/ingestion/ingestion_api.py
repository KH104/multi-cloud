from datetime import datetime, timezone
from typing import Optional
from uuid import uuid4

from fastapi import FastAPI
from pydantic import BaseModel, Field

from app.common.local_stream import shared_stream
from app.common.logging_utils import get_logger

logger = get_logger(__name__)
app = FastAPI(title="Multi-Cloud Fraud Ingestion API", version="1.0.0")


class TransactionIn(BaseModel):
    transaction_id: Optional[str] = None
    user_id: str = Field(..., min_length=1)
    amount: float = Field(..., gt=0)
    location: str
    previous_location: Optional[str] = None
    merchant_category: str = "general"
    device_id: str = "unknown-device"
    timestamp: Optional[str] = None


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "queue_size": shared_stream.size()}


@app.post("/transactions")
def ingest_transaction(tx: TransactionIn) -> dict:
    event = tx.model_dump()
    event["transaction_id"] = event["transaction_id"] or str(uuid4())
    event["timestamp"] = event["timestamp"] or datetime.now(timezone.utc).isoformat()

    shared_stream.publish(event)
    logger.info(
        "received transaction_id=%s user_id=%s amount=%s",
        event["transaction_id"],
        event["user_id"],
        event["amount"],
    )
    return {
        "status": "accepted",
        "transaction_id": event["transaction_id"],
        "queue_size": shared_stream.size(),
    }
