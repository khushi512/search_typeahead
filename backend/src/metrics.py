import threading
from collections import deque

_lock = threading.Lock()
_hits = 0
_misses = 0
_latencies = deque(maxlen=1000)   # last 1000 /suggest latencies in ms
_searches_received = 0
_freq_writes = 0                   # writes to Redis DB 0
_sugg_updates = 0                  # cache rebuilds triggered by batch processor


def record_hit():
    global _hits
    with _lock:
        _hits += 1


def record_miss():
    global _misses
    with _lock:
        _misses += 1


def record_latency(ms: float):
    with _lock:
        _latencies.append(ms)


def record_search():
    global _searches_received
    with _lock:
        _searches_received += 1


def record_freq_write():
    global _freq_writes
    with _lock:
        _freq_writes += 1


def record_sugg_update():
    global _sugg_updates
    with _lock:
        _sugg_updates += 1


def get_stats() -> dict:
    with _lock:
        total_requests = _hits + _misses
        sorted_lat = sorted(_latencies)
        p95 = sorted_lat[int(len(sorted_lat) * 0.95)] if sorted_lat else 0
        avg = sum(sorted_lat) / len(sorted_lat) if sorted_lat else 0
        return {
            "cache_hits": _hits,
            "cache_misses": _misses,
            "cache_hit_rate": f"{(_hits / total_requests * 100):.1f}%" if total_requests else "0%",
            "p95_latency_ms": round(p95, 2),
            "avg_latency_ms": round(avg, 2),
            "searches_received": _searches_received,
            "freq_db_writes": _freq_writes,
            "sugg_cache_updates": _sugg_updates,
            "write_reduction": f"{(_searches_received / max(_freq_writes, 1)):.1f}x",
        }
