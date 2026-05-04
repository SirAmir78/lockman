from __future__ import annotations

import time
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Generator

from .backends.base import LockBackend
from .backends.file_backend import FileLockBackend
from .exceptions import LockConflictError, LockTimeoutError


@dataclass(slots=True)
class LockConfig:
    wait: bool = True
    timeout: float = 10.0
    poll_interval: float = 0.1


class Lock:
    def __init__(
        self,
        key: str,
        backend: LockBackend | None = None,
        wait: bool = True,
        timeout: float = 10.0,
        poll_interval: float = 0.1,
        ttl: float | None = None,
    ) -> None:
        self.key = key
        self.backend = backend or FileLockBackend()
        self.config = LockConfig(wait=wait, timeout=timeout, poll_interval=poll_interval)
        self.ttl = ttl
        self._acquired = False

    def acquire(self) -> bool:
        start = time.monotonic()
        while True:
            if self.backend.acquire(self.key, ttl=self.ttl):
                self._acquired = True
                return True

            if not self.config.wait:
                return False

            if time.monotonic() - start >= self.config.timeout:
                return False

            time.sleep(self.config.poll_interval)

    def release(self) -> None:
        if self._acquired:
            self.backend.release(self.key)
            self._acquired = False


@contextmanager
def lock(
    key: str,
    *,
    backend: LockBackend | None = None,
    wait: bool = True,
    timeout: float = 10.0,
    poll_interval: float = 0.1,
    ttl: float | None = None,
) -> Generator[Lock, None, None]:
    lock_obj = Lock(
        key=key,
        backend=backend,
        wait=wait,
        timeout=timeout,
        poll_interval=poll_interval,
        ttl=ttl,
    )
    acquired = lock_obj.acquire()
    if not acquired:
        if wait:
            raise LockTimeoutError(f"Timed out while acquiring lock '{key}'")
        raise LockConflictError(f"Lock '{key}' is already held")

    try:
        yield lock_obj
    finally:
        lock_obj.release()


def force_release(key: str, *, backend: LockBackend | None = None) -> None:
    """Clear any held lock for *key* without having acquired it in this process.

    Use when another worker crashed, was killed, or hung without releasing,
    leaving a stale lock (especially with :class:`~lockman.backends.FileLockBackend`).
    """
    b = backend or FileLockBackend()
    b.force_release(key)