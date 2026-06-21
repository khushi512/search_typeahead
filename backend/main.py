import time
from fastapi import FastAPI, Query
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import src.metrics as metrics
from src.suggestions_store import get_suggestions, get_ring_state, get_node_for
from src.batch_processor import log_search, get_stats as batch_stats
from src.decay_job import start_decay_job, get_stats as decay_stats
from src.frequency_store import get_all_queries
from src.loader import load_dataset
from src.redis_client import cache_redis

app = FastAPI(title="Search Typeahead System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup():
    load_dataset()
    start_decay_job()
    print("[main] Ready.")


# ─── Models ──────────────────────────────────────────────────────────────────

class SearchBody(BaseModel):
    query: str


# ─── Routes ──────────────────────────────────────────────────────────────────

@app.get("/suggest")
def suggest(q: str = Query(default="")):
    q = q.strip().lower()

    # From class notes: show suggestions only for 3–50 char inputs
    if len(q) < 3 or len(q) > 50:
        return {"suggestions": [], "query": q, "latency_ms": 0}

    start = time.perf_counter()
    suggestions, debug = get_suggestions(q)
    latency_ms = round((time.perf_counter() - start) * 1000, 2)

    metrics.record_latency(latency_ms)
    if debug["hit"]:
        metrics.record_hit()
    else:
        metrics.record_miss()

    return {
        "suggestions": suggestions,
        "query": q,
        "latency_ms": latency_ms,
        "cache_hit": debug["hit"],
        "cache_node": debug["node"],
        "cache_key": debug["cache_key"],
        "ttl_seconds": debug["ttl_seconds"],
    }


@app.post("/search")
def search(body: SearchBody):
    query = body.query.strip().lower()
    if query:
        log_search(query)
    return {"message": "Searched", "query": query}


@app.get("/trending")
def trending():
    """Top 10 queries by current count (reflects decay + recent searches)."""
    all_queries = get_all_queries()
    all_queries.sort(key=lambda x: x[1], reverse=True)
    top = [{"query": q, "count": c} for q, c in all_queries[:10]]
    return {"trending": top}


@app.get("/cache/debug")
def cache_debug(prefix: str = Query(...)):
    prefix = prefix.strip().lower()
    node = get_node_for(prefix)
    key = f"sugg:{node}:{prefix}"
    raw = cache_redis.get(key)
    ttl = cache_redis.ttl(key)
    return {
        "prefix": prefix,
        "node": node,
        "cache_key": key,
        "hit": raw is not None,
        "ttl_seconds": ttl,
        "ring_state": get_ring_state(),
    }


@app.get("/metrics")
def get_metrics():
    return {
        **metrics.get_stats(),
        "batch": batch_stats(),
        "decay": decay_stats(),
    }


@app.get("/health")
def health():
    return {"status": "ok"}


# ─── Serve frontend ───────────────────────────────────────────────────────────
# Registered last so API routes take priority
import os
if os.path.exists("frontend"):
    app.mount("/", StaticFiles(directory="frontend", html=True), name="static")
