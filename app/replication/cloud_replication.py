import json
from typing import Dict, Optional

from app.common.logging_utils import get_logger
from config.settings import settings

logger = get_logger(__name__)


class CloudReplicator:
    def __init__(self) -> None:
        self.gcp_publisher: Optional[object] = None
        self.gcp_topic_path: Optional[str] = None
        self.azure_producer: Optional[object] = None

        if settings.enable_gcp_replication:
            self._init_gcp()
        if settings.enable_azure_replication:
            self._init_azure()

    def _init_gcp(self) -> None:
        try:
            from google.cloud import pubsub_v1

            self.gcp_publisher = pubsub_v1.PublisherClient()
            self.gcp_topic_path = self.gcp_publisher.topic_path(
                settings.gcp_project_id, settings.gcp_pubsub_topic
            )
            logger.info("GCP Pub/Sub adapter enabled")
        except Exception as exc:
            logger.warning("GCP adapter disabled: %s", exc)
            self.gcp_publisher = None

    def _init_azure(self) -> None:
        try:
            from azure.eventhub import EventData, EventHubProducerClient

            self._azure_event_data = EventData
            self.azure_producer = EventHubProducerClient.from_connection_string(
                conn_str=settings.azure_eventhub_connection_str,
                eventhub_name=settings.azure_eventhub_name,
            )
            logger.info("Azure Event Hub adapter enabled")
        except Exception as exc:
            logger.warning("Azure adapter disabled: %s", exc)
            self.azure_producer = None

    def _write_local_replication_log(self, event: Dict) -> None:
        with open(settings.replication_log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(event) + "\n")

    def _publish_gcp(self, event: Dict) -> None:
        if not self.gcp_publisher or not self.gcp_topic_path:
            return
        payload = json.dumps(event).encode("utf-8")
        self.gcp_publisher.publish(self.gcp_topic_path, payload)

    def _publish_azure(self, event: Dict) -> None:
        if not self.azure_producer:
            return
        event_data_batch = self.azure_producer.create_batch()
        event_data_batch.add(self._azure_event_data(json.dumps(event)))
        self.azure_producer.send_batch(event_data_batch)

    def replicate_event(self, event: Dict) -> None:
        self._write_local_replication_log(event)

        if settings.runtime_mode == "local":
            logger.info("replication(local-sim): tx=%s", event["transaction_id"])
            return

        try:
            self._publish_gcp(event)
        except Exception as exc:
            logger.warning("GCP publish failed: %s", exc)

        try:
            self._publish_azure(event)
        except Exception as exc:
            logger.warning("Azure publish failed: %s", exc)
