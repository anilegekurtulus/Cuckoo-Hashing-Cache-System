import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "src"))

from cuckoo_cache import CuckooCache


def test_insert_and_get():
    cache = CuckooCache(capacity=8)
    cache.set("a", "1")
    assert cache.get("a") == "1"


def test_update_existing_key():
    cache = CuckooCache(capacity=8)
    cache.set("a", "1")
    cache.set("a", "2")
    assert cache.get("a") == "2"
    assert cache.size == 1


def test_delete():
    cache = CuckooCache(capacity=8)
    cache.set("a", "1")
    assert cache.delete("a") is True
    assert cache.get("a") is None


def test_resize_at_load_factor():
    cache = CuckooCache(capacity=4)
    old_capacity = cache.capacity
    for i in range(10):
        cache.set(f"k{i}", i)
    assert cache.capacity > old_capacity
    for i in range(10):
        assert cache.get(f"k{i}") == i
