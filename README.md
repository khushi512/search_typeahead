# Search Typeahead System

Distributed search suggestion system built with Python (FastAPI) + Redis + Docker.

---

## Architecture

```
User types "iph"
      │
      ▼  GET /suggest?q=iph
┌─────────────────────┐
│   FastAPI Backend   │
│ consistent_hash(iph)│ ──► node1
└─────────────────────┘
             │
             ▼
┌────────────────────────────────────────┐
│   Redis DB 1  (Suggestion Cache)       │
│   GET  sugg:node1:iph                  │
└────────┬──────────────────┬────────────┘
         │ HIT              │ MISS
         │ return JSON      │
         ▼                  ▼
      < 5ms       Redis DB 0 (Freq Store)
                  SCAN freq:iph*
                  pipeline GET all
                  sort → top 10
                  SET sugg:node1:iph EX 60
                  return results

POST /search ("iphone 15"):
  Sampling gate (10%) ──► INCRBY freq:iphone15 in DB 0
                                    │
                         count % BATCH_SIZE == 0?
                                    │ YES
                         DEL  sugg:*:iph* (cache invalidation)

Decay job (every 30s):
  ALL counts × 0.9  ──►  FLUSHDB on DB 1  (forces fresh rebuild)
```

Two Redis databases in one container:
- **DB 0** — Frequency Store: `freq:{query}` → integer count
- **DB 1** — Suggestion Cache: `sugg:{node}:{prefix}` → JSON array (top 10)

---

## Quick Start

**1. Generate dataset**
```bash
python scripts/generate_dataset.py
# writes data/queries.csv (~120k rows)
```

**2. Start with Docker**
```bash
docker compose up --build
```

App is at `http://localhost:8000`

**3. Run without Docker (local dev)**
```bash
pip install -r backend/requirements.txt
set REDIS_HOST=localhost   # Windows
# export REDIS_HOST=localhost  # Mac/Linux
cd backend
uvicorn main:app --reload --port 8000
```

---

## API

| Endpoint | Method | Description |
|---|---|---|
| `/suggest?q=<prefix>` | GET | Top 10 suggestions, cache-first |
| `/search` | POST | Record search, returns `{"message":"Searched"}` |
| `/trending` | GET | Top 10 by current decay score |
| `/cache/debug?prefix=<prefix>` | GET | Node routing + hit/miss + TTL |
| `/metrics` | GET | Cache hit rate, p95 latency, write reduction |
| `/health` | GET | Liveness check |

---

## Design Decisions

### Two Redis databases
Class notes: `"just call redis.inc(searchQuery)"` — Redis INCR is O(1), < 1 ms, handles 100k+ ops/sec. DB 0 is the source of truth for counts. DB 1 is the distributed suggestion cache. Separating them makes cache flushes safe — flushing DB 1 never touches the frequency data.

### Consistent Hashing
3 physical nodes × 100 virtual nodes = 300 ring positions (SHA-256).  
`consistent_hash("iph")` → walk clockwise → `node1` → read `sugg:node1:iph`.  
Adding or removing a node remaps only ~1/N of keys, avoiding a full cache reset.

### Sampling Gate
Only `SAMPLE_RATE` (default 10%) of searches trigger a frequency write to DB 0.  
This is an unbiased random sample — all queries retain their relative popularity. Write load to DB 0 is reduced 10×. Trade-off: counts are approximations; short search sessions may not register at all.

### Batch Gate
After a sampled write updates the count, the suggestion cache in DB 1 is only invalidated when `new_count % BATCH_SIZE == 0`. This reduces cache invalidation by a further BATCH_SIZE (default 5) factor.

**Combined write reduction** = 1 / (SAMPLE_RATE × 1/BATCH_SIZE) = 1 / (0.1 × 0.2) = **50× fewer cache invalidations** vs naive approach.

### Batch Write Failure Trade-offs
The current design writes to Redis DB 0 synchronously on every sampled search. Because there is no intermediate buffer beyond the sampling gate, the failure scenarios are:

| Failure | Impact | Mitigation |
|---|---|---|
| App crash between sampled writes | At most 1 search count lost per crash (writes are immediate on sampling) | Acceptable for typeahead; counts are approximate by design |
| App crash before batch gate fires | Cache invalidation is delayed; stale suggestions served until TTL expires (60 s) | TTL acts as a natural safety net |
| Redis DB 0 unavailable | All frequency writes fail silently; search still returns "Searched" | Redis persistence (AOF) should be enabled in production |
| Redis DB 1 unavailable | Cache always misses; every request hits DB 0 | System degrades gracefully; suggestions still served from DB 0 |

In production, the frequency write path would be replaced with a durable message queue (e.g. Kafka or Redis Streams) so that in-flight counts survive a crash. Counts would be consumed and written in background workers, giving true batching with replay on failure.

### Trending (Decay)
Every `DECAY_INTERVAL` seconds: `new_count = old_count × DECAY_FACTOR (0.9)`

```
Day 1 (1000 searches): count = 1000
Day 2 (1000 searches): count = 0.9 × 1000 + 1000 = 1900
Day 3 (1000 searches): count = 0.9 × 1900 + 1000 = 2710
...
Steady state:          count = 1000 / (1 - 0.9) = 10,000
```

A query searched heavily today will outscore a stale query with a higher historical count. After decay, DB 1 is flushed so the next suggestion request rebuilds from the updated DB 0 counts.

### Cache Pre-Warming
On startup, the loader pre-warms DB 1 with top-10 suggestions for every 3–7 character prefix in the dataset. This ensures the first user request for common prefixes like `iph`, `mac`, `pyt` is always a cache HIT, not a MISS.

### Negative Caching
Empty results (queries with no matching dataset entries) are also cached with a 60 s TTL. This prevents repeated full scans of DB 0 for searches that will never return results.

---

## Dataset

Synthetically generated — 120,000+ queries across tech, shopping, health, sports, entertainment, travel, food, and education categories.  
Counts follow a Zipf distribution: `count = 1,000,000 / rank^1.1`  
(top query ~1 M searches; rank 10,000 ~630 searches).

Generate: `python scripts/generate_dataset.py`  
Output: `data/queries.csv` (columns: `query`, `count`)

---

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `REDIS_HOST` | `localhost` | Redis hostname |
| `REDIS_PORT` | `6379` | Redis port |
| `SAMPLE_RATE` | `0.1` | Fraction of searches that write to DB 0 |
| `BATCH_SIZE` | `5` | Count milestone that triggers cache invalidation |
| `DECAY_FACTOR` | `0.9` | Per-cycle count multiplier for trending decay |
| `DECAY_INTERVAL` | `30` | Seconds between decay cycles (30 s demo / 3600 s prod) |
| `CACHE_TTL` | `60` | Seconds before a cache entry expires |
| `DATASET_PATH` | `/app/data/queries.csv` | Path to the dataset CSV inside the container |
