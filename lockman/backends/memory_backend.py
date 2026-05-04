from __future__ import annotations

from threading import Lock


class MemoryLockBackend:
    def __init__(self) -> None:
        self._guard = Lock()
        self._held_keys: set[str] = set()

    def acquire(self, key: str, ttl: float | None = None) -> bool:
        del ttl  # TTL is reserved for distributed backends.
        with self._guard:
            if key in self._held_keys:
                return False
            self._held_keys.add(key)
            return True

    def release(self, key: str) -> None:
        with self._guard:
            self._held_keys.discard(key)

    def force_release(self, key: str) -> None:
        self.release(key)
