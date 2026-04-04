from app.common.local_stream import shared_stream
from app.processing.stream_processor import StreamProcessor
from app.replication.cloud_replication import CloudReplicator
from app.storage.storage_handler import StorageHandler


def main() -> None:
    storage = StorageHandler()
    replicator = CloudReplicator()
    processor = StreamProcessor(stream=shared_stream, storage=storage, replicator=replicator)
    processor.run_forever()


if __name__ == "__main__":
    main()
