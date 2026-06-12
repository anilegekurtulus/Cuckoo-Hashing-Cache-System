# Anıl Ege KURTULUŞ - Cuckoo Hashing Cache System

**Course:** Algorithm Analysis  
**Topic:** Hash Tables and Collision Resolution  
**Scientific article:** Pagh, R., & Rodler, F. F. (2001). *Cuckoo Hashing*. Journal of Algorithms.

## Project Summary

This project implements a high-performance cache system similar to Memcached using **Cuckoo Hashing**. The main goal is to guarantee **O(1) worst-case lookup time** by storing each key in one of two possible hash locations.

## Features

- SET, GET, DELETE cache operations
- Two hash tables and two independent hash functions
- Constant-time lookup by checking only two possible cells
- Dynamic resizing when load factor reaches 50%
- Rehashing when a displacement cycle is detected
- TTL support for expiring cache entries
- Visual web interface with table state and step-by-step tracing
- Memory profiling comparison against separate chaining
- Benchmark script and unit tests

## How to Run

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Run Benchmarks

```bash
python benchmark.py
```

This creates:

- `docs/benchmark_results.csv`
- `docs/lookup_benchmark.png`
- `docs/memory_comparison.png`

## Run Tests

```bash
pytest tests
```

## Notes About Submission

The provided assignment file lists the topics, scientific papers, project assignments, and evaluation criteria. It does **not** include a submission platform, deadline, or exact upload format. Please check the course LMS/Classroom announcement for the final submission location.
