from __future__ import annotations

import hashlib
import os
import tempfile
from pathlib import Path


class FileLockBackend:
    def __init__(self, base_path: str | Path | None = None) -> None:
        root = Path(base_path) if base_path is not None else Path(tempfile.gettempdir()) / "lockman"
        root.mkdir(parents=True, exist_ok=True)
        self.base_path = root

    def _path(self, key: str) -> Path:
        safe_name = hashlib.sha256(key.encode("utf-8")).hexdigest()
        return self.base_path / f"{safe_name}.lock"

    def acquire(self, key: str, ttl: float | None = None) -> bool:
        del ttl  # File backend does not enforce TTL in v1.
        path = self._path(key)
        flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY
        try:
            fd = os.open(path, flags)
            os.close(fd)
            return True
        except FileExistsError:
            return False

    def release(self, key: str) -> None:
        path = self._path(key)
        try:
            path.unlink()
        except FileNotFoundError:
            return

    def force_release(self, key: str) -> None:
        self.release(key)
