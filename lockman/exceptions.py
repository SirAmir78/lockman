class LockError(Exception):
    """Base lock-related error."""


class LockConflictError(LockError):
    """Raised when lock acquisition fails in non-wait mode."""


class LockTimeoutError(LockError):
    """Raised when lock acquisition times out in wait mode."""
