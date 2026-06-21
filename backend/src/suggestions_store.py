import json
import os
from src.redis_client import cache_redis
from src.consistent_hash import ConsistentHashRing
from src.frequency_store import get_top_by_prefix

CACHE_TTL = int(os.getenv("CACHE_TTL", "60"))

# Single ring shared across the process — 3 logical nodes, 100 virtual nodes each
ring = ConsistentHashRing(nodes=["node0", "node1", "node2"], virtual_nodes=100)


def _cache_key(node: str, prefix: str) -> str:
    return f"sugg:{node}:{prefix}"


def get_suggestions(prefix: str) -> tuple:
    """
    Cache-first lookup.
    1. Consistent-hash the prefix to find its owning cache node.
    2. Try to read from that node (DB 1).
    3. On miss: rebuild from freq store (DB 0) and populate cache.
    Returns (suggestions_list, debug_info).
    """
    node = ring.get_node(prefix)
    key = _cache_key(node, prefix)

    raw = cache_redis.get(key)
    ttl = cache_redis.ttl(key)
    debug = {"node": node, "cache_key": key, "hit": bool(raw), "ttl_seconds": ttl}

    if raw:
        return json.loads(raw), debug

    # Cache MISS — rebuild from primary store (Redis DB 0)
    suggestions = get_top_by_prefix(prefix, limit=10)
    # Cache even empty results (negative caching) so repeated misses don't hit DB 0
    cache_redis.setex(key, CACHE_TTL, json.dumps(suggestions))
    debug["hit"] = False
    debug["ttl_seconds"] = CACHE_TTL  # just set, so TTL is fresh
    return suggestions, debug


def set_suggestions(prefix: str, suggestions: list):
    """Directly write suggestions into the correct cache node."""
    node = ring.get_node(prefix)
    key = _cache_key(node, prefix)
    cache_redis.setex(key, CACHE_TTL, json.dumps(suggestions))


def invalidate_for_query(query: str):
    """
    Delete cache entries for every prefix of the given query.
    Called by batch processor after a frequency update so the next
    request rebuilds fresh suggestions from DB 0.
    """
    from src.prefix_utils import get_prefixes
    for prefix in get_prefixes(query):
        node = ring.get_node(prefix)
        key = _cache_key(node, prefix)
        cache_redis.delete(key)


def get_ring_state() -> dict:
    return ring.get_ring_state()


def get_node_for(prefix: str) -> str:
    return ring.get_node(prefix)
