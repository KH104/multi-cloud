# Setup & Run Instructions

## 1. Install dependencies

```
cd project
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 2. Optional environment variables

```
export RUNTIME_MODE=local
export HIGH_AMOUNT_THRESHOLD=1000
export FRAUD_SCORE_THRESHOLD=60

# Optional cloud toggles
export ENABLE_GCP_REPLICATION=false
export ENABLE_AZURE_REPLICATION=false
```

## Run Demo (Local End-to-End)

```
cd project
python -m scripts.run_local_demo --total 60 --eps 6 --scenario mixed
```

Other scenarios:

```
python -m scripts.run_local_demo --total 30 --eps 8 --scenario high_amount
python -m scripts.run_local_demo --total 30 --eps 15 --scenario rapid_frequency
python -m scripts.run_local_demo --total 30 --eps 6 --scenario location_mismatch
```

## Module-by-Module

### `fraud_detection.py`
Applies all 3 fraud rules, returns `risk_score`, `triggered_rules`, `is_fraud`.
```
python -c "from app.processing.fraud_detection import score_transaction; print(score_transaction({'amount':1500,'location':'A','previous_location':'B'}, 3))"
```

### `storage_handler.py`
Creates SQLite tables, stores all + fraud-only events, tracks 1-minute recent counts.
```
python -c "from app.storage.storage_handler import StorageHandler; s=StorageHandler(); print(s.summary_counts())"
```

### `stream_processor.py`
Reads from stream, scores, stores, replicates.
```
python -m scripts.start_processor
```

### `ingestion_api.py`
Exposes `POST /transactions`.
```
python -m scripts.start_api
```
```
curl -X POST http://127.0.0.1:8000/transactions \
  -H 'Content-Type: application/json' \
  -d '{"user_id":"user-1","amount":1250,"location":"London","previous_location":"Tokyo","merchant_category":"travel","device_id":"dev-1"}'
```

### `transaction_generator.py`
Generates synthetic transaction traffic.
```
python -m app.ingestion.transaction_generator --api-url http://127.0.0.1:8000 --total 40 --eps 5 --scenario mixed
```

### `cloud_replication.py`
Fans out to GCP Pub/Sub / Azure Event Hub if enabled; runs automatically from `stream_processor.py`.

### `dashboard.py`
```
streamlit run dashboard/dashboard.py
```

## Storage Outputs

All data persisted under `project/data/`:
- SQLite DB: `fraud_pipeline.db`
- JSONL logs: `all_transactions.jsonl`, `fraud_alerts.jsonl`, `replicated_events.jsonl`

## Constraints and Assumptions

- Designed for project/demo use, not production hardening.
- Uses mock cloud credentials/placeholders by default.
- Local mode is the primary fully-functional execution path.
