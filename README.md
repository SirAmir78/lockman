# lockman

`lockman` provides singular-execution locking primitives for Python functions and critical sections.

## Features

- `@locked(...)` decorator to prevent duplicate function runs.
- `with lock(...):` context manager for explicit lock guards.
- Pluggable backends (v1: memory and file).
- Conflict handling modes: wait, raise, or skip.

## Install

```bash
pip install lockman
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

## Decorator options

- `key`: lock key string or callable key factory.
- `backend`: backend instance implementing acquire/release.
- `on_conflict`: `"wait"` (default), `"raise"`, or `"skip"`.
- `skip_return`: return value used when conflict mode is skip.
- `timeout`, `poll_interval`, `ttl`: lock timing options.
