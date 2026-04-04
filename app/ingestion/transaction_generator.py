import argparse
import random
import time
from datetime import datetime, timezone
from typing import Dict, List
from uuid import uuid4

import requests

from app.common.logging_utils import get_logger

logger = get_logger(__name__)

LOCATIONS = ["NewYork", "London", "Berlin", "Tokyo", "Dubai", "Singapore", "Sydney"]
MERCHANT_CATEGORIES = ["grocery", "electronics", "travel", "dining", "fuel", "shopping"]


def build_transaction(user_id: str, force_fraud_mode: str = "mixed") -> Dict:
    location = random.choice(LOCATIONS)
    previous_location = location
    amount = round(random.uniform(10, 900), 2)

    if force_fraud_mode == "high_amount":
        amount = round(random.uniform(1200, 3000), 2)
    elif force_fraud_mode == "location_mismatch":
        previous_location = random.choice([l for l in LOCATIONS if l != location])
    elif force_fraud_mode == "mixed" and random.random() < 0.2:
        amount = round(random.uniform(1200, 3000), 2)

    return {
        "transaction_id": str(uuid4()),
        "user_id": user_id,
        "amount": amount,
        "location": location,
        "previous_location": previous_location,
        "merchant_category": random.choice(MERCHANT_CATEGORIES),
        "device_id": f"device-{random.randint(1, 8)}",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


def run_generator(api_url: str, total: int, events_per_second: float, scenario: str) -> None:
    users: List[str] = ["user-1001", "user-1002", "user-1003"]
    interval = 1.0 / events_per_second if events_per_second > 0 else 0.2

    for i in range(total):
        if scenario == "rapid_frequency":
            user_id = "user-rapid"
            mode = "normal"
        elif scenario == "high_amount":
            user_id = random.choice(users)
            mode = "high_amount"
        elif scenario == "location_mismatch":
            user_id = random.choice(users)
            mode = "location_mismatch"
        else:
            user_id = random.choice(users)
            mode = "mixed"

        tx = build_transaction(user_id=user_id, force_fraud_mode=mode)

        try:
            resp = requests.post(f"{api_url}/transactions", json=tx, timeout=5)
            logger.info("generated #%s id=%s api_status=%s", i + 1, tx["transaction_id"], resp.status_code)
        except requests.RequestException as exc:
            logger.error("generator failed to send transaction: %s", exc)

        time.sleep(interval)


def main() -> None:
    parser = argparse.ArgumentParser(description="Synthetic transaction generator")
    parser.add_argument("--api-url", default="http://127.0.0.1:8000", help="Ingestion API URL")
    parser.add_argument("--total", type=int, default=50, help="Total transactions to generate")
    parser.add_argument("--eps", type=float, default=5.0, help="Events per second")
    parser.add_argument(
        "--scenario",
        default="mixed",
        choices=["mixed", "high_amount", "rapid_frequency", "location_mismatch"],
        help="Traffic pattern",
    )
    args = parser.parse_args()

    run_generator(args.api_url, args.total, args.eps, args.scenario)


if __name__ == "__main__":
    main()
