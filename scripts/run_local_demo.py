import argparse
import threading
import time

import uvicorn

from app.common.local_stream import shared_stream
from app.ingestion.ingestion_api import app
from app.ingestion.transaction_generator import run_generator
from app.processing.stream_processor import StreamProcessor
from app.replication.cloud_replication import CloudReplicator
from app.storage.storage_handler import StorageHandler


def start_api(host: str, port: int) -> uvicorn.Server:
    config = uvicorn.Config(app=app, host=host, port=port, log_level="info")
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    time.sleep(1.5)
    return server


def main() -> None:
    parser = argparse.ArgumentParser(description="Run local end-to-end fraud pipeline demo")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--total", type=int, default=50)
    parser.add_argument("--eps", type=float, default=5.0)
    parser.add_argument(
        "--scenario",
        default="mixed",
        choices=["mixed", "high_amount", "rapid_frequency", "location_mismatch"],
    )
    args = parser.parse_args()

    storage = StorageHandler()
    replicator = CloudReplicator()
    processor = StreamProcessor(stream=shared_stream, storage=storage, replicator=replicator)

    processor_thread = threading.Thread(target=processor.run_forever, daemon=True)
    processor_thread.start()

    server = start_api(args.host, args.port)

    try:
        run_generator(
            api_url=f"http://{args.host}:{args.port}",
            total=args.total,
            events_per_second=args.eps,
            scenario=args.scenario,
        )
        time.sleep(2)
        summary = storage.summary_counts()
        print("\nDemo complete")
        print(f"Total transactions stored: {summary['total_transactions']}")
        print(f"Fraud alerts stored: {summary['fraud_alerts']}")
    finally:
        processor.stop()
        server.should_exit = True
        time.sleep(1)


if __name__ == "__main__":
    main()
