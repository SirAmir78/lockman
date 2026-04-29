from __future__ import annotations

from typing import Protocol


class LockBackend(Protocol):
    def acquire(self, key: str, ttl: float | None = None) -> bool:
        ...

    def release(self, key: str) -> None:
        ...
