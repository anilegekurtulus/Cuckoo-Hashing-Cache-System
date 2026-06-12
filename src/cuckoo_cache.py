"""Cuckoo Hashing based cache system.

Student 3 - Hash Tables and Collision Resolution
Core goal: O(1) worst-case lookup with dynamic resizing and rehashing.
"""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import random
import time
from typing import Any, List, Optional, Tuple


@dataclass
class Entry:
    key: str
    value: Any
    expire_at: Optional[float] = None

    def is_expired(self) -> bool:
        return self.expire_at is not None and time.time() >= self.expire_at


class CuckooCache:
    """A small Memcached-like cache implemented with Cuckoo Hashing.

    Two hash tables are used. A key can live in exactly one of two possible
    positions: table1[h1(key)] or table2[h2(key)]. This gives constant-time
    lookup because searching checks only two cells.
    """

    def __init__(self, capacity: int = 16, max_load_factor: float = 0.50, max_kicks: int = 32):
        if capacity < 4:
            capacity = 4
        self.capacity = self._next_power_of_two(capacity)
        self.max_load_factor = max_load_factor
        self.max_kicks = max_kicks
        self.table1: List[Optional[Entry]] = [None] * self.capacity
        self.table2: List[Optional[Entry]] = [None] * self.capacity
        self.size = 0
        self.seed1 = random.randrange(1, 1_000_000)
        self.seed2 = random.randrange(1, 1_000_000)
        self.last_trace: List[str] = []

    @staticmethod
    def _next_power_of_two(n: int) -> int:
        power = 1
        while power < n:
            power *= 2
        return power

    def _hash(self, key: str, seed: int) -> int:
        data = f"{seed}:{key}".encode("utf-8")
        digest = hashlib.blake2b(data, digest_size=8).digest()
        return int.from_bytes(digest, "big") % self.capacity

    def _h1(self, key: str) -> int:
        return self._hash(key, self.seed1)

    def _h2(self, key: str) -> int:
        return self._hash(key, self.seed2)

    def load_factor(self) -> float:
        return self.size / (2 * self.capacity)

    def _find_location(self, key: str) -> Optional[Tuple[int, int]]:
        i = self._h1(key)
        e1 = self.table1[i]
        if e1 and e1.key == key:
            return 1, i
        j = self._h2(key)
        e2 = self.table2[j]
        if e2 and e2.key == key:
            return 2, j
        return None

    def set(self, key: str, value: Any, ttl_seconds: Optional[int] = None) -> None:
        """Insert or update an item. Resize when total load reaches 50%."""
        self.last_trace = [f"SET key='{key}', value='{value}'"]
        expire_at = time.time() + ttl_seconds if ttl_seconds else None

        location = self._find_location(key)
        if location:
            table_no, index = location
            table = self.table1 if table_no == 1 else self.table2
            table[index] = Entry(key, value, expire_at)
            self.last_trace.append(f"Key already exists. Updated T{table_no}[{index}].")
            return

        if (self.size + 1) / (2 * self.capacity) >= self.max_load_factor:
            self.last_trace.append("Load factor reached 50%. Resizing before insertion.")
            self._resize(self.capacity * 2)

        self._insert_entry(Entry(key, value, expire_at))

    def _insert_entry(self, entry: Entry) -> None:
        current = entry
        table_no = 1
        visited_edges = set()

        for step in range(1, self.max_kicks + 1):
            if table_no == 1:
                index = self._h1(current.key)
                edge = (1, index, current.key)
                if self.table1[index] is None:
                    self.table1[index] = current
                    self.size += 1
                    self.last_trace.append(f"Step {step}: placed '{current.key}' in T1[{index}].")
                    return
                self.last_trace.append(f"Step {step}: T1[{index}] occupied by '{self.table1[index].key}'. Kicking it out.")
                current, self.table1[index] = self.table1[index], current
                table_no = 2
            else:
                index = self._h2(current.key)
                edge = (2, index, current.key)
                if self.table2[index] is None:
                    self.table2[index] = current
                    self.size += 1
                    self.last_trace.append(f"Step {step}: placed '{current.key}' in T2[{index}].")
                    return
                self.last_trace.append(f"Step {step}: T2[{index}] occupied by '{self.table2[index].key}'. Kicking it out.")
                current, self.table2[index] = self.table2[index], current
                table_no = 1

            if edge in visited_edges:
                self.last_trace.append("Cycle detected in the displacement graph.")
                break
            visited_edges.add(edge)

        self.last_trace.append("Insertion could not finish safely. Rehashing with a larger table.")
        old_items = self.items()
        old_items.append((current.key, current.value, current.expire_at))
        self._rebuild(self.capacity * 2, old_items)

    def get(self, key: str) -> Optional[Any]:
        """Return a value with O(1) worst-case lookup: check only two cells."""
        self.last_trace = [f"GET key='{key}'"]
        i = self._h1(key)
        self.last_trace.append(f"Check T1[{i}].")
        e1 = self.table1[i]
        if e1 and e1.key == key:
            if e1.is_expired():
                self.delete(key)
                return None
            self.last_trace.append("Found in table 1.")
            return e1.value

        j = self._h2(key)
        self.last_trace.append(f"Check T2[{j}].")
        e2 = self.table2[j]
        if e2 and e2.key == key:
            if e2.is_expired():
                self.delete(key)
                return None
            self.last_trace.append("Found in table 2.")
            return e2.value

        self.last_trace.append("Key not found.")
        return None

    def delete(self, key: str) -> bool:
        self.last_trace = [f"DELETE key='{key}'"]
        location = self._find_location(key)
        if not location:
            self.last_trace.append("Key not found. Nothing deleted.")
            return False
        table_no, index = location
        if table_no == 1:
            self.table1[index] = None
        else:
            self.table2[index] = None
        self.size -= 1
        self.last_trace.append(f"Deleted from T{table_no}[{index}].")
        return True

    def clear_expired(self) -> int:
        removed = 0
        for table in (self.table1, self.table2):
            for index, entry in enumerate(table):
                if entry and entry.is_expired():
                    table[index] = None
                    self.size -= 1
                    removed += 1
        return removed

    def items(self) -> List[Tuple[str, Any, Optional[float]]]:
        result: List[Tuple[str, Any, Optional[float]]] = []
        for entry in self.table1 + self.table2:
            if entry is not None and not entry.is_expired():
                result.append((entry.key, entry.value, entry.expire_at))
        return result

    def _resize(self, new_capacity: int) -> None:
        self._rebuild(new_capacity, self.items())

    def _rebuild(self, new_capacity: int, items: List[Tuple[str, Any, Optional[float]]]) -> None:
        self.capacity = self._next_power_of_two(new_capacity)
        self.table1 = [None] * self.capacity
        self.table2 = [None] * self.capacity
        self.size = 0
        self.seed1 = random.randrange(1, 1_000_000)
        self.seed2 = random.randrange(1, 1_000_000)
        self.last_trace.append(f"Rehash started. New capacity per table: {self.capacity}.")
        for key, value, expire_at in items:
            self._insert_entry(Entry(key, value, expire_at))
