from __future__ import annotations

import random
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.append(str(ROOT / "src"))

from cuckoo_cache import CuckooCache  # noqa: E402
from chaining_cache import ChainingCache  # noqa: E402
from memory_tools import deep_size  # noqa: E402

st.set_page_config(page_title="Cuckoo Cache System", layout="wide")

st.title("Student 3 - Cuckoo Hashing Cache System")
st.caption("Hash Tables and Collision Resolution | Algorithm Analysis Final Project")

if "cache" not in st.session_state:
    st.session_state.cache = CuckooCache(capacity=8)
if "last_result" not in st.session_state:
    st.session_state.last_result = "No operation yet."

cache: CuckooCache = st.session_state.cache

with st.sidebar:
    st.header("Cache Operation")
    key = st.text_input("Key", value="user:1")
    value = st.text_input("Value", value="Anil")
    ttl = st.number_input("TTL seconds (0 = no TTL)", min_value=0, value=0, step=1)

    col_a, col_b, col_c = st.columns(3)
    with col_a:
        if st.button("SET", use_container_width=True):
            cache.set(key, value, ttl_seconds=ttl or None)
            st.session_state.last_result = f"Inserted/updated key: {key}"
    with col_b:
        if st.button("GET", use_container_width=True):
            result = cache.get(key)
            st.session_state.last_result = f"GET result: {result}"
    with col_c:
        if st.button("DELETE", use_container_width=True):
            deleted = cache.delete(key)
            st.session_state.last_result = f"Deleted: {deleted}"

    st.divider()
    if st.button("Add 12 demo records", use_container_width=True):
        for i in range(12):
            cache.set(f"item:{random.randint(1,999)}", f"value-{random.randint(1,999)}")
        st.session_state.last_result = "Demo records inserted."

    if st.button("Clear and restart", use_container_width=True):
        st.session_state.cache = CuckooCache(capacity=8)
        st.session_state.last_result = "Cache restarted."
        st.rerun()

metric1, metric2, metric3, metric4 = st.columns(4)
metric1.metric("Items", cache.size)
metric2.metric("Cells", 2 * cache.capacity)
metric3.metric("Load Factor", f"{cache.load_factor():.2%}")
metric4.metric("Rule", "Resize at 50%")

st.success(st.session_state.last_result)

left, right = st.columns([1.2, 1])

with left:
    st.subheader("Visual Hash Tables")
    rows = []
    for i in range(cache.capacity):
        t1 = cache.table1[i]
        t2 = cache.table2[i]
        rows.append({
            "Index": i,
            "Table 1": "-" if t1 is None else f"{t1.key} : {t1.value}",
            "Table 2": "-" if t2 is None else f"{t2.key} : {t2.value}",
        })
    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, hide_index=True)

with right:
    st.subheader("Step-by-step Trace")
    for line in cache.last_trace[-20:]:
        st.write("• " + line)

st.divider()

col1, col2 = st.columns(2)
with col1:
    st.subheader("Why lookup is O(1)")
    st.write(
        "For a key, Cuckoo Hashing calculates two possible positions. "
        "The GET operation checks only Table 1 at h1(key) and Table 2 at h2(key). "
        "It does not scan a bucket or traverse a chain."
    )

with col2:
    st.subheader("Memory Profile Demo")
    n = st.slider("Number of generated records", 100, 5000, 1000, step=100)
    if st.button("Run memory comparison"):
        cuckoo = CuckooCache(capacity=n * 2)
        chain = ChainingCache(capacity=n)
        for i in range(n):
            k = f"key-{i}"
            v = f"value-{i}"
            cuckoo.set(k, v)
            chain.set(k, v)
        result = pd.DataFrame([
            {"Method": "Cuckoo Hashing", "Approx. Memory KB": round(deep_size(cuckoo)/1024, 2)},
            {"Method": "Separate Chaining", "Approx. Memory KB": round(deep_size(chain)/1024, 2)},
        ])
        st.bar_chart(result.set_index("Method"))
        st.dataframe(result, hide_index=True, use_container_width=True)
