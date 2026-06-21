from src.redis_client import freq_redis


def increment(query: str, amount: int = 1) -> int:
    """Increment count for query in DB 0. Returns new count."""
    return int(freq_redis.incrby(f"freq:{query}", amount))


def get_count(query: str) -> int:
    val = freq_redis.get(f"freq:{query}")
    return int(val) if val else 0


def set_count(query: str, count: int):
    if count < 1:
        freq_redis.delete(f"freq:{query}")
    else:
        freq_redis.set(f"freq:{query}", int(count))


def get_top_by_prefix(prefix: str, limit: int = 10) -> list:
    """
    Scan DB 0 for all keys matching freq:{prefix}* and return top-limit by count.
    Called only on cache MISS. Uses pipeline to batch all GET calls into one round-trip.
    """
    pattern = f"freq:{prefix.lower()}*"
    all_keys = []
    cursor = 0
    while True:
        cursor, keys = freq_redis.scan(cursor, match=pattern, count=10000)
        all_keys.extend(keys)
        if cursor == 0:
            break

    if not all_keys:
        return []

    pipe = freq_redis.pipeline()
    for key in all_keys:
        pipe.get(key)
    values = pipe.execute()

    results = []
    for key, val in zip(all_keys, values):
        if val:
            query_text = key[len("freq:"):]
            results.append({"query": query_text, "count": int(val)})

    results.sort(key=lambda x: x["count"], reverse=True)
    return results[:limit]


def get_all_queries() -> list:
    """Return all (query, count) pairs. Used by decay job and trending."""
    all_keys = []
    cursor = 0
    while True:
        cursor, keys = freq_redis.scan(cursor, match="freq:*", count=10000)
        all_keys.extend(keys)
        if cursor == 0:
            break

    if not all_keys:
        return []

    pipe = freq_redis.pipeline()
    for key in all_keys:
        pipe.get(key)
    values = pipe.execute()

    results = []
    for key, val in zip(all_keys, values):
        if val:
            results.append((key[len("freq:"):], int(val)))
    return results
