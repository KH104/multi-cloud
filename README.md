# Multi-Cloud Real-Time Fraud Detection Data Pipeline

## Project Overview
This project simulates real-time financial transactions and detects fraud using a rule-based engine.

It is designed as an event-driven pipeline with multi-cloud architecture mapping:
- AWS: API Gateway -> Kinesis -> Lambda -> DynamoDB (mapped in code)
- GCP: Pub/Sub -> BigQuery (adapter-ready)
- Azure: Event Hub -> Azure Functions -> Blob Storage (adapter-ready)

A fully runnable local simulation mode is included using:
- FastAPI for ingestion
- Python queue for streaming
- SQLite + JSONL logs for storage
- Streamlit dashboard for reporting

## Architecture

```mermaid
flowchart LR
    A[Transaction Generator] --> B[FastAPI Ingestion API]
    B --> C[Local Stream Queue]
    C --> D[Stream Processor]
    D --> E[Fraud Detection Rules]
    D --> F[SQLite Transactions]
    D --> G[Fraud Alerts Table]
    D --> H[Cloud Replication Layer]
    H --> I[GCP Pub/Sub]
    H --> J[Azure Event Hub]
    H --> K[Local Replication Log]
    F --> L[Streamlit Dashboard]
    G --> L
```

## Folder Structure

```text
project/
|-- app/
|   |-- ingestion/
|   |   |-- ingestion_api.py
|   |   `-- transaction_generator.py
|   |-- processing/
|   |   |-- fraud_detection.py
|   |   `-- stream_processor.py
|   |-- replication/
|   |   `-- cloud_replication.py
|   |-- storage/
|   |   `-- storage_handler.py
|   `-- common/
|-- config/
|   `-- settings.py
|-- scripts/
|   |-- run_local_demo.py
|   |-- start_api.py
|   `-- start_processor.py
|-- dashboard/
|   `-- dashboard.py
|-- data/
|-- requirements.txt
`-- README.md
```

## Fraud Detection Logic
Scoring rules implemented:
- High transaction amount (`amount > HIGH_AMOUNT_THRESHOLD`) -> +50
- More than 3 transactions in 1 minute (same user) -> +30
- Location mismatch (`location != previous_location`) -> +20

Fraud condition:
- Mark as `FRAUD` when `risk_score > FRAUD_SCORE_THRESHOLD` (default threshold = 60)

## Setup

### 1. Install dependencies
```bash
cd project
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Optional environment variables
```bash
export RUNTIME_MODE=local
export HIGH_AMOUNT_THRESHOLD=1000
export FRAUD_SCORE_THRESHOLD=60

# Optional cloud toggles
export ENABLE_GCP_REPLICATION=false
export ENABLE_AZURE_REPLICATION=false
```

## Run Demo (Local End-to-End)

Single command demo:
```bash
cd project
python -m scripts.run_local_demo --total 60 --eps 6 --scenario mixed
```

Other scenarios:
```bash
python -m scripts.run_local_demo --total 30 --eps 8 --scenario high_amount
python -m scripts.run_local_demo --total 30 --eps 15 --scenario rapid_frequency
python -m scripts.run_local_demo --total 30 --eps 6 --scenario location_mismatch
```

Expected console output includes:
- Incoming transaction IDs
- Risk score
- Triggered rules
- Fraud decision (`FRAUD` or `LEGIT`)

## Module-by-Module Implementation and How To Run

### 1) `fraud_detection.py`
What it does:
- Applies all 3 fraud rules and returns `risk_score`, `triggered_rules`, and `is_fraud`.

How to run quickly:
```bash
cd project
python -c "from app.processing.fraud_detection import score_transaction; print(score_transaction({'amount':1500,'location':'A','previous_location':'B'}, 3))"
```

### 2) `storage_handler.py`
What it does:
- Creates SQLite tables for all transactions and fraud alerts.
- Stores all events and fraud-only events separately.
- Provides 1-minute recent transaction count by user.

How to run quickly:
```bash
cd project
python -c "from app.storage.storage_handler import StorageHandler; s=StorageHandler(); print(s.summary_counts())"
```

### 3) `stream_processor.py`
What it does:
- Reads events from stream.
- Runs fraud scoring.
- Logs and stores processed records.
- Calls replication layer.

How to run:
```bash
cd project
python -m scripts.start_processor
```

### 4) `ingestion_api.py`
What it does:
- Exposes `POST /transactions` to receive transaction events.
- Pushes events into stream queue.

How to run:
```bash
cd project
python -m scripts.start_api
```

Test request:
```bash
curl -X POST http://127.0.0.1:8000/transactions \
  -H 'Content-Type: application/json' \
  -d '{"user_id":"user-1","amount":1250,"location":"London","previous_location":"Tokyo","merchant_category":"travel","device_id":"dev-1"}'
```

### 5) `transaction_generator.py`
What it does:
- Generates synthetic real-time transaction traffic.
- Supports fraud-focused scenarios.

How to run:
```bash
cd project
python -m app.ingestion.transaction_generator --api-url http://127.0.0.1:8000 --total 40 --eps 5 --scenario mixed
```

### 6) `cloud_replication.py`
What it does:
- Simulates multi-cloud fan-out and logs replication events locally.
- Can optionally publish to GCP Pub/Sub and Azure Event Hub if enabled and configured.

How to run:
- It runs automatically from `stream_processor.py`.
- Enable cloud toggles via env vars and provide real credentials if needed.

### 7) `dashboard.py` (optional but included)
What it does:
- Shows total transactions, fraud alert count, latest alerts, and recent processed events.

How to run:
```bash
cd project
streamlit run dashboard/dashboard.py
```

## Storage Outputs
All data is persisted under `project/data/`:
- SQLite DB: `fraud_pipeline.db`
- JSONL logs:
  - `all_transactions.jsonl`
  - `fraud_alerts.jsonl`
  - `replicated_events.jsonl`

## Multi-Cloud Notes (Deployment Mapping)

### AWS (Primary Ingestion & Processing)
In production mapping:
- API Gateway receives transaction payloads
- Kinesis streams events
- Lambda runs fraud logic
- DynamoDB stores transactions

Current code includes resource placeholders and can be extended using `boto3` clients from `config/settings.py`.

### GCP (Analytics Layer)
- Pub/Sub publisher adapter included.
- BigQuery integration can be added in replicator extension using `google-cloud-bigquery`.

### Azure (Reporting Layer)
- Event Hub producer adapter included.
- Azure Function trigger contract can consume Event Hub events.
- Blob archival adapter can be added with `azure-storage-blob`.

## Sample Output
Example processing log lines:
```text
INFO | received transaction_id=... user_id=user-1001 amount=1520.78
INFO | incoming=... amount=1520.78 user=user-1001 score=70 result=FRAUD rules=high_transaction_amount, location_mismatch
INFO | replication(local-sim): tx=...
```

## Constraints and Assumptions
- Designed for project/demo use, not production hardening.
- Uses mock cloud credentials/placeholders by default.
- Local mode is the primary fully-functional execution path.
