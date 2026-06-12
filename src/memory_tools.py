from __future__ import annotations
import sys
from typing import Any, Set


def deep_size(obj: Any, seen: Set[int] | None = None) -> int:
    """Approximate recursive memory usage of Python objects."""
    if seen is None:
        seen = set()
    obj_id = id(obj)
    if obj_id in seen:
        return 0
    seen.add(obj_id)

    size = sys.getsizeof(obj)
    if isinstance(obj, dict):
        size += sum(deep_size(k, seen) + deep_size(v, seen) for k, v in obj.items())
    elif hasattr(obj, "__dict__"):
        size += deep_size(vars(obj), seen)
    elif isinstance(obj, (list, tuple, set, frozenset)):
        size += sum(deep_size(i, seen) for i in obj)
    return size
