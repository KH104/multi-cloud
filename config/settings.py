import os
from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)


@dataclass
class Settings:
    app_name: str = "Multi-Cloud Fraud Pipeline"
    runtime_mode: str = os.getenv("RUNTIME_MODE", "local")

    high_amount_threshold: float = float(os.getenv("HIGH_AMOUNT_THRESHOLD", "1000"))
    fraud_score_threshold: int = int(os.getenv("FRAUD_SCORE_THRESHOLD", "60"))

    sqlite_path: str = os.getenv("SQLITE_PATH", str(DATA_DIR / "fraud_pipeline.db"))
    all_transactions_log_path: str = os.getenv(
        "ALL_TRANSACTIONS_LOG_PATH", str(DATA_DIR / "all_transactions.jsonl")
    )
    fraud_alerts_log_path: str = os.getenv(
        "FRAUD_ALERTS_LOG_PATH", str(DATA_DIR / "fraud_alerts.jsonl")
    )
    replication_log_path: str = os.getenv(
        "REPLICATION_LOG_PATH", str(DATA_DIR / "replicated_events.jsonl")
    )

    enable_gcp_replication: bool = os.getenv("ENABLE_GCP_REPLICATION", "false").lower() == "true"
    enable_azure_replication: bool = os.getenv("ENABLE_AZURE_REPLICATION", "false").lower() == "true"

    # AWS placeholders
    aws_region: str = os.getenv("AWS_REGION", "us-east-1")
    aws_kinesis_stream_name: str = os.getenv("AWS_KINESIS_STREAM_NAME", "transactions-stream")
    aws_dynamodb_table_name: str = os.getenv("AWS_DYNAMODB_TABLE_NAME", "transactions")

    # GCP placeholders
    gcp_project_id: str = os.getenv("GCP_PROJECT_ID", "your-gcp-project-id")
    gcp_pubsub_topic: str = os.getenv("GCP_PUBSUB_TOPIC", "fraud-events")
    gcp_bigquery_dataset: str = os.getenv("GCP_BIGQUERY_DATASET", "fraud_dataset")
    gcp_bigquery_table: str = os.getenv("GCP_BIGQUERY_TABLE", "transactions_analytics")

    # Azure placeholders
    azure_eventhub_connection_str: str = os.getenv(
        "AZURE_EVENTHUB_CONNECTION_STR", "Endpoint=sb://<namespace>.servicebus.windows.net/;SharedAccessKeyName=<keyName>;SharedAccessKey=<key>"
    )
    azure_eventhub_name: str = os.getenv("AZURE_EVENTHUB_NAME", "fraud-events-hub")
    azure_blob_connection_str: str = os.getenv(
        "AZURE_BLOB_CONNECTION_STR", "DefaultEndpointsProtocol=https;AccountName=<account>;AccountKey=<key>;EndpointSuffix=core.windows.net"
    )
    azure_blob_container: str = os.getenv("AZURE_BLOB_CONTAINER", "fraud-archive")


settings = Settings()
