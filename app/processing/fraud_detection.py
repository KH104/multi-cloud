from dataclasses import dataclass
from typing import List, Tuple

from config.settings import settings


@dataclass
class FraudDecision:
    risk_score: int
    triggered_rules: List[str]
    is_fraud: bool


def score_transaction(transaction: dict, recent_transaction_count: int) -> FraudDecision:
    score = 0
    triggered_rules: List[str] = []

    amount = float(transaction.get("amount", 0))
    if amount > settings.high_amount_threshold:
        score += 50
        triggered_rules.append("high_transaction_amount")

    # If this current transaction makes the count exceed 3 in one minute.
    if (recent_transaction_count + 1) > 3:
        score += 30
        triggered_rules.append("high_frequency_1min")

    location = transaction.get("location")
    previous_location = transaction.get("previous_location")
    if location and previous_location and location != previous_location:
        score += 20
        triggered_rules.append("location_mismatch")

    return FraudDecision(
        risk_score=score,
        triggered_rules=triggered_rules,
        is_fraud=score > settings.fraud_score_threshold,
    )


def explain_score(decision: FraudDecision) -> Tuple[int, str]:
    if not decision.triggered_rules:
        return decision.risk_score, "no rules triggered"
    return decision.risk_score, ", ".join(decision.triggered_rules)
