import pytest

from lockman import LockConflictError, LockTimeoutError, lock
from lockman.backends import MemoryLockBackend


def test_context_manager_wait_false_raises_conflict() -> None:
    backend = MemoryLockBackend()
    assert backend.acquire("k1") is True
    with pytest.raises(LockConflictError):
        with lock("k1", backend=backend, wait=False):
            pass


def test_context_manager_wait_timeout_raises_timeout() -> None:
    backend = MemoryLockBackend()
    assert backend.acquire("k1") is True
    with pytest.raises(LockTimeoutError):
        with lock("k1", backend=backend, wait=True, timeout=0.01, poll_interval=0.001):
            pass


def test_context_manager_releases_on_exit() -> None:
    backend = MemoryLockBackend()
    with lock("k1", backend=backend):
        assert backend.acquire("k1") is False
    assert backend.acquire("k1") is True
