def get_prefixes(query: str, min_len: int = 3) -> list:
    """Return all prefixes of query from min_len up to full length."""
    q = query.lower().strip()
    return [q[:i] for i in range(min_len, len(q) + 1)]
