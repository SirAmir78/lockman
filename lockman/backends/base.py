from __future__ import annotations

from typing import Protocol


class LockBackend(Protocol):
    def acquire(self, key: str, ttl: float | None = None) -> bool:
        ...

    def release(self, key: str) -> None:
        ...

    def force_release(self, key: str) -> None:
        """Clear any lock held for *key* without requiring a prior acquire in this process."""
        ...
