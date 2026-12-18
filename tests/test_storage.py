from pathlib import Path

from sec_ratios.storage import CacheStore


def test_cache_set_get_and_clear(tmp_path: Path) -> None:
    store = CacheStore(db_path=tmp_path / "cache.db", ttl_seconds=60)
    assert store.get("missing") is None

    store.set("aapl", {"revenue": 100})
    assert store.get("aapl") == {"revenue": 100}

    store.clear()
    assert store.get("aapl") is None


def test_cache_ttl_expiration(tmp_path: Path) -> None:
    store = CacheStore(db_path=tmp_path / "cache.db", ttl_seconds=-1)
    store.set("expired", {"ok": True})
    assert store.get("expired") is None
