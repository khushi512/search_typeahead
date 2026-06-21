import csv
import os
import json
from collections import defaultdict
from src.redis_client import freq_redis, cache_redis
from src.consistent_hash import ConsistentHashRing
from src.prefix_utils import get_prefixes

DATASET_PATH = os.getenv("DATASET_PATH", "/app/data/queries.csv")
CACHE_TTL = int(os.getenv("CACHE_TTL", "60"))

ring = ConsistentHashRing(nodes=["node0", "node1", "node2"], virtual_nodes=100)


def load_dataset():
    if not os.path.exists(DATASET_PATH):
        print(f"[loader] Dataset not found at {DATASET_PATH}. Run scripts/generate_dataset.py first.")
        return 0

    existing = freq_redis.dbsize()
    if existing > 1000:
        print(f"[loader] Dataset already loaded ({existing} keys in DB 0). Skipping.")
        _build_prefix_cache()
        return existing

    print("[loader] Loading dataset into Redis DB 0 ...")
    loaded = 0
    rows = []

    with open(DATASET_PATH, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            query = row["query"].strip().lower()
            try:
                count = int(row["count"])
            except (ValueError, KeyError):
                count = 1
            if query and len(query) >= 3 and count > 0:
                rows.append((query, count))

    # Bulk-load into DB 0 with pipeline
    pipe = freq_redis.pipeline()
    for i, (query, count) in enumerate(rows):
        pipe.set(f"freq:{query}", count)
        if (i + 1) % 5000 == 0:
            pipe.execute()
            pipe = freq_redis.pipeline()
            print(f"[loader]   {i + 1} queries loaded ...")
    pipe.execute()
    loaded = len(rows)
    print(f"[loader] Done. {loaded} queries in DB 0.")

    _build_prefix_cache(rows)
    return loaded


def _build_prefix_cache(rows: list = None):
    """
    Pre-warm DB 1 with top-10 suggestions for all 3–5 letter prefixes.
    This ensures the cache is hot from the first request.
    """
    print("[loader] Pre-warming suggestions cache (DB 1) ...")

    if rows is None:
        from src.frequency_store import get_all_queries
        rows = get_all_queries()

    # Sort by count descending so we keep only the top 10 per prefix
    rows_sorted = sorted(rows, key=lambda x: x[1] if isinstance(x, tuple) else x["count"], reverse=True)

    prefix_map = defaultdict(list)
    for item in rows_sorted:
        query = item[0] if isinstance(item, tuple) else item["query"]
        count = item[1] if isinstance(item, tuple) else item["count"]
        for prefix in get_prefixes(query, min_len=3):
            if len(prefix) > 7:          # only pre-warm up to length 7
                break
            if len(prefix_map[prefix]) < 10:
                prefix_map[prefix].append({"query": query, "count": count})

    pipe = cache_redis.pipeline()
    for prefix, suggestions in prefix_map.items():
        node = ring.get_node(prefix)
        key = f"sugg:{node}:{prefix}"
        pipe.setex(key, CACHE_TTL, json.dumps(suggestions))
    pipe.execute()

    print(f"[loader] Pre-warmed {len(prefix_map)} prefix entries in DB 1.")
