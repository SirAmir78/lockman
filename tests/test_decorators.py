import threading
import time

import pytest

from lockman import LockConflictError, locked
from lockman.backends import MemoryLockBackend


def test_locked_skip_returns_default_when_conflict() -> None:
    backend = MemoryLockBackend()
    entered = threading.Event()
    release = threading.Event()

    @locked(key="job:skip", backend=backend)
    def first() -> str:
        entered.set()
        release.wait(timeout=1.0)
        return "done"

    @locked(key="job:skip", backend=backend, on_conflict="skip", skip_return="skipped")
    def second() -> str:
        return "should-not-run"

    t = threading.Thread(target=first)
    t.start()
    entered.wait(timeout=1.0)
    time.sleep(0.01)
    assert second() == "skipped"
    release.set()
    t.join(timeout=1.0)


def test_locked_raise_raises_conflict_when_not_available() -> None:
    backend = MemoryLockBackend()
    assert backend.acquire("job:raise") is True

    @locked(key="job:raise", backend=backend, on_conflict="raise")
    def handler() -> str:
        return "ok"

    with pytest.raises(LockConflictError):
        handler()


def test_locked_key_factory_uses_arguments() -> None:
    backend = MemoryLockBackend()
    calls: list[int] = []

    def key_factory(item_id: int) -> str:
        return f"item:{item_id}"

    @locked(key=key_factory, backend=backend)
    def run(item_id: int) -> int:
        calls.append(item_id)
        return item_id

    assert run(7) == 7
    assert calls == [7]
