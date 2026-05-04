from __future__ import annotations

import hashlib
import math
import secrets
import threading
from typing import Any


class RedisLockBackend:
    """Distributed lock using Redis ``SET key token NX`` with token-verified release.

    ``release`` only removes the key if it still holds the token from ``acquire``, using a
    ``WATCH`` / ``MULTI`` / ``EXEC`` transaction so it stays atomic without Lua.

    ``force_release`` deletes the key unconditionally (for stale locks after crashes).

    Requires the ``redis`` package: ``pip install lockman[redis]``.
    """

    def __init__(
        self,
        client: Any,
        *,
        key_prefix: str = "lockman:",
    ) -> None:
        try:
            import redis  # noqa: F401
        except ImportError as e:  # pragma: no cover - exercised when redis missing
            raise ImportError(
                "RedisLockBackend requires the 'redis' package. "
                "Install with: pip install lockman[redis]  (or uv add 'lockman[redis]')"
            ) from e

        self._client = client
        self._key_prefix = key_prefix
        self._guard = threading.Lock()
        self._tokens: dict[str, str] = {}

    def _redis_key(self, key: str) -> str:
        digest = hashlib.sha256(key.encode("utf-8")).hexdigest()
        return f"{self._key_prefix}{digest}"

    @staticmethod
    def _same_token(current: Any, token: str) -> bool:
        if current is None:
            return False
        if isinstance(current, bytes):
            return current.decode("utf-8") == token
        return current == token

    @staticmethod
    def _ttl_px(ttl: float | None) -> int | None:
        if ttl is None:
            return None
        return max(1, int(math.ceil(ttl * 1000)))

    def acquire(self, key: str, ttl: float | None = None) -> bool:
        from redis.exceptions import RedisError

        token = secrets.token_hex(16)
        rkey = self._redis_key(key)
        px = self._ttl_px(ttl)
        try:
            if px is not None:
                ok = self._client.set(rkey, token, nx=True, px=px)
            else:
                ok = self._client.set(rkey, token, nx=True)
        except RedisError:
            return False
        if ok:
            with self._guard:
                self._tokens[key] = token
            return True
        return False

    def release(self, key: str) -> None:
        from redis.exceptions import RedisError, WatchError

        with self._guard:
            token = self._tokens.pop(key, None)
        if token is None:
            return
        rkey = self._redis_key(key)
        try:
            for _ in range(1000):
                try:
                    with self._client.pipeline() as pipe:
                        pipe.watch(rkey)
                        cur = pipe.get(rkey)
                        if not self._same_token(cur, token):
                            pipe.unwatch()
                            return
                        pipe.multi()
                        pipe.delete(rkey)
                        pipe.execute()
                    return
                except WatchError:
                    continue
        except RedisError:
            return

    def force_release(self, key: str) -> None:
        from redis.exceptions import RedisError

        rkey = self._redis_key(key)
        try:
            self._client.delete(rkey)
        except RedisError:
            return
        with self._guard:
            self._tokens.pop(key, None)
