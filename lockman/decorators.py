from __future__ import annotations

from functools import wraps
from typing import Any, Callable, TypeVar

from .backends.base import LockBackend
from .core import lock
from .exceptions import LockConflictError, LockTimeoutError

F = TypeVar("F", bound=Callable[..., Any])
KeyFactory = Callable[..., str]


def _resolve_key(
    func: Callable[..., Any],
    key: str | KeyFactory | None,
    args: tuple[Any, ...],
    kwargs: dict[str, Any],
) -> str:
    if callable(key):
        return key(*args, **kwargs)
    if isinstance(key, str):
        return key
    return f"{func.__module__}.{func.__qualname__}"


def locked(
    *,
    key: str | KeyFactory | None = None,
    backend: LockBackend | None = None,
    wait: bool = True,
    timeout: float = 10.0,
    poll_interval: float = 0.1,
    ttl: float | None = None,
    on_conflict: str = "wait",
    skip_return: Any = None,
) -> Callable[[F], F]:
    if on_conflict not in {"wait", "raise", "skip"}:
        raise ValueError("on_conflict must be one of: 'wait', 'raise', 'skip'")

    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            lock_key = _resolve_key(func, key, args, kwargs)
            effective_wait = wait if on_conflict == "wait" else False
            try:
                with lock(
                    lock_key,
                    backend=backend,
                    wait=effective_wait,
                    timeout=timeout,
                    poll_interval=poll_interval,
                    ttl=ttl,
                ):
                    return func(*args, **kwargs)
            except (LockConflictError, LockTimeoutError):
                if on_conflict == "skip":
                    return skip_return
                raise

        return wrapper  # type: ignore[return-value]

    return decorator
