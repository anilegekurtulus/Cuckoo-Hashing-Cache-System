from __future__ import annotations

import random
import sys
import time
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.append(str(ROOT / "src"))

from cuckoo_cache import CuckooCache  # noqa: E402
from chaining_cache import ChainingCache  # noqa: E402
from memory_tools import deep_size  # noqa: E402


def benchmark_lookup(n: int, queries: int = 20_000):
    keys = [f"key-{i}" for i in range(n)]
    cuckoo = CuckooCache(capacity=n * 2)
    chaining = ChainingCache(capacity=n)

    for k in keys:
        cuckoo.set(k, "x")
        chaining.set(k, "x")

    query_keys = [random.choice(keys) for _ in range(queries)]

    start = time.perf_counter()
    for k in query_keys:
        cuckoo.get(k)
    cuckoo_time = time.perf_counter() - start

    start = time.perf_counter()
    for k in query_keys:
        chaining.get(k)
    chaining_time = time.perf_counter() - start

    return {
        "records": n,
        "cuckoo_lookup_ms": cuckoo_time * 1000,
        "chaining_lookup_ms": chaining_time * 1000,
        "cuckoo_memory_kb": deep_size(cuckoo) / 1024,
        "chaining_memory_kb": deep_size(chaining) / 1024,
    }


def main():
    results = [benchmark_lookup(n) for n in [100, 500, 1000, 2500, 5000, 10000]]
    df = pd.DataFrame(results)
    out_dir = ROOT / "docs"
    out_dir.mkdir(exist_ok=True)
    df.to_csv(out_dir / "benchmark_results.csv", index=False)

    plt.figure(figsize=(8, 5))
    plt.plot(df["records"], df["cuckoo_lookup_ms"], marker="o", label="Cuckoo Hashing")
    plt.plot(df["records"], df["chaining_lookup_ms"], marker="o", label="Separate Chaining")
    plt.xlabel("Number of records")
    plt.ylabel("Lookup time for 20,000 queries (ms)")
    plt.title("Lookup Benchmark")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_dir / "lookup_benchmark.png", dpi=180)

    plt.figure(figsize=(8, 5))
    plt.plot(df["records"], df["cuckoo_memory_kb"], marker="o", label="Cuckoo Hashing")
    plt.plot(df["records"], df["chaining_memory_kb"], marker="o", label="Separate Chaining")
    plt.xlabel("Number of records")
    plt.ylabel("Approximate memory usage (KB)")
    plt.title("Memory Overhead Comparison")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_dir / "memory_comparison.png", dpi=180)

    print(df)
    print(f"Results saved to {out_dir}")


if __name__ == "__main__":
    main()
