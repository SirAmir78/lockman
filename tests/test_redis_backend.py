import time

import pytest

fakeredis = pytest.importorskip("fakeredis", reason="fakeredis not installed")

from lockman.backends import RedisLockBackend  # noqa: E402


def test_redis_backend_acquire_release() -> None:
    client = fakeredis.FakeRedis(decode_responses=True)
    backend = RedisLockBackend(client)
    assert backend.acquire("job:1") is True
    assert backend.acquire("job:1") is False
    backend.release("job:1")
    assert backend.acquire("job:1") is True


def test_redis_backend_force_release() -> None:
    client = fakeredis.FakeRedis(decode_responses=True)
    backend = RedisLockBackend(client)
    assert backend.acquire("job:1") is True
    assert backend.acquire("job:1") is False
    backend.force_release("job:1")
    assert backend.acquire("job:1") is True


def test_redis_backend_ttl_expires() -> None:
    client = fakeredis.FakeRedis(decode_responses=True)
    backend = RedisLockBackend(client)
    assert backend.acquire("job:1", ttl=0.05) is True
    assert backend.acquire("job:1") is False
    time.sleep(0.08)
    assert backend.acquire("job:1") is True
