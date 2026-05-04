# lockman

`lockman` provides singular-execution locking primitives for Python functions and critical sections.

## Features

- `@locked(...)` decorator to prevent duplicate function runs.
- `with lock(...):` context manager for explicit lock guards.
- Pluggable backends: in-memory, filesystem, and Redis (optional extra).
- Conflict handling modes: wait, raise, or skip.

## Install

```bash
pip install lockman
pip install 'lockman[redis]'   # Redis backend (redis-py)
```

With [uv](https://docs.astral.sh/uv/):

```bash
uv pip install lockman
uv pip install 'lockman[redis]'
```

## Quick start

```python
from lockman import locked, lock
from lockman.backends import MemoryLockBackend

backend = MemoryLockBackend()

@locked(key="jobs:sync", backend=backend, on_conflict="wait", timeout=5)
def sync_job():
    print("running exactly once per key")

with lock("jobs:cleanup", backend=backend, wait=True, timeout=2):
    print("critical section")
```

### Redis

Uses ``SET … NX`` with a random token per acquire; ``release`` deletes only if the token still matches (via ``WATCH`` / ``MULTI``). Pass an existing ``redis.Redis`` client and optionally a ``key_prefix``:

```python
import redis
from lockman.backends import RedisLockBackend

client = redis.Redis(host="localhost", port=6379, decode_responses=True)
backend = RedisLockBackend(client, key_prefix="myapp:lock:")
```

## Decorator options

- `key`: lock key string or callable key factory.
- `backend`: backend instance implementing acquire/release.
- `on_conflict`: `"wait"` (default), `"raise"`, or `"skip"`.
- `skip_return`: return value used when conflict mode is skip.
- `timeout`, `poll_interval`, `ttl`: lock timing options.
