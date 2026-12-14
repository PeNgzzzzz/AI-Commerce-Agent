"""A bounded per-process cache for API text embeddings, never shopping results."""

from __future__ import annotations

import hashlib
import threading
import time
from collections import OrderedDict
from collections.abc import Callable
from concurrent.futures import Future
from contextvars import ContextVar

from .metrics import CACHE

Key = tuple[str, str, bytes]
Vector = tuple[float, ...]


class TextVectorCache:
    def __init__(self, capacity: int, ttl: int):
        self.capacity = capacity
        self.ttl = ttl
        self._entries: OrderedDict[Key, tuple[float, Vector]] = OrderedDict()
        self._pending: dict[Key, Future[Vector]] = {}
        self._lock = threading.Lock()

    def get(self, provider: str, model: str, text: str, encode: Callable[[], list[float]]) -> list[float]:
        if not self.capacity:
            CACHE.labels("disabled").inc()
            return encode()
        key = (provider, model, hashlib.sha256(text.encode()).digest())
        with self._lock:
            if entry := self._entries.get(key):
                expires, vector = entry
                if expires > time.monotonic():
                    self._entries.move_to_end(key)
                    CACHE.labels("hit").inc()
                    return list(vector)
                del self._entries[key]
            future = self._pending.get(key)
            owner = future is None
            if owner:
                self._pending[key] = future = Future()

        # Never hold the cache lock over inference or while waiting for a peer.
        if not owner:
            CACHE.labels("coalesced").inc()
            return list(future.result())
        CACHE.labels("miss").inc()
        try:
            vector = tuple(encode())
            with self._lock:
                self._entries[key] = (time.monotonic() + self.ttl, vector)
                while len(self._entries) > self.capacity:
                    self._entries.popitem(last=False)
            future.set_result(vector)
            return list(vector)
        except BaseException as exc:
            future.set_exception(exc)
            raise
        finally:
            with self._lock:
                del self._pending[key]


# API middleware sets this only for the duration of a request. Offline training,
# index construction and direct retrieval benchmarks always call the encoder.
request_cache: ContextVar[TextVectorCache | None] = ContextVar("api_embedding_cache", default=None)
