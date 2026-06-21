import hashlib
import bisect


class ConsistentHashRing:
    """
    Consistent hashing ring.

    From class notes:
      - Multiple virtual nodes per physical node ensures even key distribution.
      - Adding/removing a node only remaps ~1/N keys (N = number of nodes).
      - SHA-256 of "nodeId:vnode:i" gives the ring position for each virtual node.
      - To find the owner of a key: hash the key, walk clockwise to the next
        ring position — that position's node owns the key.
    """

    def __init__(self, nodes: list, virtual_nodes: int = 100):
        self.virtual_nodes = virtual_nodes
        self._ring = {}          # position (int) → node_id
        self._sorted_keys = []   # sorted list of positions
        for node in nodes:
            self.add_node(node)

    def _hash(self, key: str) -> int:
        digest = hashlib.sha256(key.encode()).hexdigest()
        return int(digest[:8], 16)   # first 4 bytes → uint32

    def add_node(self, node_id: str):
        for i in range(self.virtual_nodes):
            pos = self._hash(f"{node_id}:vnode:{i}")
            self._ring[pos] = node_id
        self._sorted_keys = sorted(self._ring.keys())

    def remove_node(self, node_id: str):
        for i in range(self.virtual_nodes):
            pos = self._hash(f"{node_id}:vnode:{i}")
            self._ring.pop(pos, None)
        self._sorted_keys = sorted(self._ring.keys())

    def get_node(self, key: str) -> str:
        if not self._ring:
            raise ValueError("Hash ring is empty")
        pos = self._hash(key)
        idx = bisect.bisect_right(self._sorted_keys, pos)
        # wrap around to first node if past the end of the ring
        if idx == len(self._sorted_keys):
            idx = 0
        return self._ring[self._sorted_keys[idx]]

    def get_ring_state(self) -> dict:
        distribution = {}
        for node in self._ring.values():
            distribution[node] = distribution.get(node, 0) + 1
        return {
            "total_virtual_nodes": len(self._sorted_keys),
            "virtual_nodes_per_physical": self.virtual_nodes,
            "distribution": distribution,
        }
