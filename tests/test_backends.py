from lockman.backends import FileLockBackend, MemoryLockBackend


def test_memory_backend_prevents_duplicate_acquire() -> None:
    backend = MemoryLockBackend()
    assert backend.acquire("job:1") is True
    assert backend.acquire("job:1") is False
    backend.release("job:1")
    assert backend.acquire("job:1") is True


def test_file_backend_prevents_duplicate_acquire(tmp_path) -> None:
    backend = FileLockBackend(base_path=tmp_path)
    assert backend.acquire("job:1") is True
    assert backend.acquire("job:1") is False
    backend.release("job:1")
    assert backend.acquire("job:1") is True
