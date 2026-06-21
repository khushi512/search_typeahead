import os
import threading
import time
from src.frequency_store import get_all_queries, set_count
from src.redis_client import cache_redis

# From class notes:
#   After each period, multiply every query's count by DECAY_FACTOR (0.9).
#   Recent searches keep their count high; inactive queries decay toward 0.
#   Formula: new_score = old_score * 0.9
#   When a query is searched again, increment adds to the decayed score,
#   giving recent queries a relative boost over stale ones.

DECAY_FACTOR = float(os.getenv("DECAY_FACTOR", "0.9"))
DECAY_INTERVAL = int(os.getenv("DECAY_INTERVAL", "30"))   # seconds (30s for demo; 3600 in prod)

_stats = {"cycles_run": 0, "last_run": None, "queries_decayed": 0}


def _run_decay():
    while True:
        time.sleep(DECAY_INTERVAL)
        queries = get_all_queries()
        decayed = 0
        for query, count in queries:
            new_count = int(count * DECAY_FACTOR)
            set_count(query, new_count)   # removes key if new_count < 1
            decayed += 1

        # Flush suggestions cache so next requests pick up updated counts
        cache_redis.flushdb()

        _stats["cycles_run"] += 1
        _stats["last_run"] = time.strftime("%H:%M:%S")
        _stats["queries_decayed"] = decayed
        print(f"[decay] cycle {_stats['cycles_run']}: decayed {decayed} queries (factor={DECAY_FACTOR})")


def start_decay_job():
    t = threading.Thread(target=_run_decay, daemon=True)
    t.start()


def get_stats() -> dict:
    return {
        "decay_factor": DECAY_FACTOR,
        "decay_interval_seconds": DECAY_INTERVAL,
        **_stats,
    }
