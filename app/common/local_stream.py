from queue import Queue, Empty
from typing import Any, Optional


class LocalStream:
    def __init__(self) -> None:
        self._queue: Queue[Any] = Queue()

    def publish(self, event: dict) -> None:
        self._queue.put(event)

    def consume(self, timeout: Optional[float] = 1.0) -> dict:
        return self._queue.get(timeout=timeout)

    def task_done(self) -> None:
        self._queue.task_done()

    def size(self) -> int:
        return self._queue.qsize()


shared_stream = LocalStream()

__all__ = ["LocalStream", "Empty", "shared_stream"]
