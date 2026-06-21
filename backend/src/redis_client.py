import os
import redis

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))

# DB 0 — Search Frequency DB: freq:{query} → count
freq_redis = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0, decode_responses=True)

# DB 1 — Top Suggestions Cache: sugg:{node}:{prefix} → JSON list
cache_redis = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=1, decode_responses=True)
