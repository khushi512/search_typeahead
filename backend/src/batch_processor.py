import os
import src.metrics as metrics
from src.sampler import should_process
from src.frequency_store import increment
from src.suggestions_store import invalidate_for_query

# From class notes:
#   fn log_search(query):
#       if not sampler.should_process(): return      ← sampling gate
#       new_count = freq_db.inc(query)               ← always write to DB 0
#       if new_count % BATCH_SIZE == 0:              ← batch gate
#           update_prefixes(query)                   ← invalidate cache in DB 1
#
# Write reduction:
#   Without batching: every sampled write → 10 cache updates (~10 prefixes/query)
#   With batching:    only every BATCH_SIZE-th sampled write → 10 cache updates
#   Reduction factor = BATCH_SIZE

BATCH_SIZE = int(os.getenv("BATCH_SIZE", "5"))

_stats = {
    "searches_received": 0,
    "sampled": 0,
    "freq_writes": 0,
    "sugg_updates": 0,
}


def log_search(query: str):
    _stats["searches_received"] += 1
    metrics.record_search()

    # Stage 1 — Sampling: skip most writes to reduce load
    if not should_process():
        return

    _stats["sampled"] += 1

    # Stage 2 — Always update frequency count in Redis DB 0
    new_count = increment(query)
    _stats["freq_writes"] += 1
    metrics.record_freq_write()

    # Stage 3 — Batch gate: only invalidate suggestions cache at count milestones
    if new_count % BATCH_SIZE == 0:
        invalidate_for_query(query)
        _stats["sugg_updates"] += 1
        metrics.record_sugg_update()


def get_stats() -> dict:
    received = _stats["searches_received"]
    freq_w = _stats["freq_writes"]
    return {
        "batch_size": BATCH_SIZE,
        "searches_received": received,
        "sampled_writes": _stats["sampled"],
        "freq_db_writes": freq_w,
        "sugg_cache_updates": _stats["sugg_updates"],
        "write_reduction": f"{(received / max(freq_w, 1)):.1f}x",
    }
