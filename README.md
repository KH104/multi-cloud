# Multi-Cloud Real-Time Fraud Detection Pipeline

A simulated **event-driven fraud detection system** modeled on a real multi-cloud production architecture — built to demonstrate how [stream processing](https://en.wikipedia.org/wiki/Stream_processing), [rule-based risk scoring](https://en.wikipedia.org/wiki/Fraud_detection), and [cross-cloud replication](https://en.wikipedia.org/wiki/Multicloud) fit together in a real-time financial system.

## Why this project

Financial fraud detection systems need to make decisions in milliseconds, on streaming data, without a single point of failure. This project reproduces that problem end-to-end: transactions are generated, ingested through an API, scored against fraud heuristics in real time, persisted, and fanned out across multiple cloud providers for redundancy and downstream analytics — all runnable locally as a fully working simulation of the production design.

## Architecture

The system is designed around a **primary cloud (AWS) for ingestion and processing**, with **secondary clouds (GCP, Azure) for analytics and reporting**, replicated asynchronously so no single provider is a bottleneck.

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

| Cloud | Role | Production mapping |
|---|---|---|
| **AWS** | Primary ingestion & processing | [API Gateway](https://aws.amazon.com/api-gateway/) → [Kinesis](https://aws.amazon.com/kinesis/) → [Lambda](https://aws.amazon.com/lambda/) → [DynamoDB](https://aws.amazon.com/dynamodb/) |
| **GCP** | Analytics layer | [Pub/Sub](https://cloud.google.com/pubsub) → [BigQuery](https://cloud.google.com/bigquery) |
| **Azure** | Reporting layer | [Event Hub](https://azure.microsoft.com/en-us/products/event-hubs) → [Azure Functions](https://azure.microsoft.com/en-us/products/functions) → [Blob Storage](https://azure.microsoft.com/en-us/products/storage/blobs) |

Locally, the pipeline runs against equivalent open primitives — [FastAPI](https://fastapi.tiangolo.com/) for ingestion, an in-process queue for streaming, [SQLite](https://www.sqlite.org/) + JSONL for storage, and [Streamlit](https://streamlit.io/) for the live dashboard — so the full flow is testable without any cloud credentials.

## Fraud Detection Logic

Risk is computed as a weighted score across three signals, each grounded in common [transaction fraud heuristics](https://en.wikipedia.org/wiki/Fraud_detection):

- **Unusual transaction size** — amount exceeds a configurable threshold → +50
- **Velocity anomaly** — more than 3 transactions from the same user within 1 minute → +30
- **Geographic inconsistency** — transaction location doesn't match the user's previous location → +20

A transaction is flagged `FRAUD` once its cumulative score crosses the configured threshold (default 60) — a simplified version of the rule-engine approach used in real-world [risk scoring systems](https://en.wikipedia.org/wiki/Credit_score#Risk-based_pricing).

## What this demonstrates

- Designing an **event-driven, decoupled pipeline** (ingestion → processing → storage → replication → reporting) rather than a monolithic script
- Mapping a **cloud-agnostic architecture** across AWS, GCP, and Azure with clear separation of responsibilities per provider
- Implementing a **rule-based risk engine** with tunable, environment-driven thresholds
- Building a **fully runnable local simulation** of a distributed system, with a live dashboard for observability

## Tech Stack

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![AWS](https://img.shields.io/badge/AWS-232F3E?style=for-the-badge&logo=amazonaws&logoColor=white)
![GCP](https://img.shields.io/badge/Google_Cloud-4285F4?style=for-the-badge&logo=googlecloud&logoColor=white)
![Azure](https://img.shields.io/badge/Azure-0078D4?style=for-the-badge&logo=microsoftazure&logoColor=white)

## Project Structure

```
project/
├── app/
│   ├── ingestion/       # API + synthetic transaction generator
│   ├── processing/      # Fraud scoring + stream processor
│   ├── replication/     # Multi-cloud fan-out layer
│   └── storage/         # SQLite + JSONL persistence
├── config/               # Environment-driven settings
├── scripts/              # Entry points (API, processor, demo)
├── dashboard/            # Streamlit reporting UI
└── data/                 # Runtime outputs (DB + logs)
```

Full setup and run instructions are in [`SETUP.md`](./SETUP.md).

---

*Built as a hands-on exploration of distributed, cloud-agnostic system design — see the [full repo](https://github.com/KH104/multi-cloud) for source.*
