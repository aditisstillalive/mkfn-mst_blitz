"""Slow, obviously-correct MST oracle: lazy Prim with a binary heap on exact ints.

Deliberately a different algorithm from main.py (Kruskal) so a shared bug is unlikely.
Usage: python3 tests/oracle.py <graph.in>   -> prints the MST weight or -1
"""
import heapq
import sys


def mst_weight(text: str) -> int:
    tok = text.split()
    n, m = int(tok[0]), int(tok[1])
    assert len(tok) == 2 + 3 * m, "edge count does not match m"
    adj = [[] for _ in range(n)]
    for i in range(m):
        u = int(tok[2 + 3 * i])
        v = int(tok[3 + 3 * i])
        w = int(tok[4 + 3 * i])
        assert 0 <= u < n and 0 <= v < n and 0 <= w < 2**62
        if u != v:
            adj[u].append((w, v))
            adj[v].append((w, u))
    seen = [False] * n
    total = 0
    count = 0
    heap = [(0, 0)]
    while heap:
        w, x = heapq.heappop(heap)
        if seen[x]:
            continue
        seen[x] = True
        count += 1
        total += w
        for e in adj[x]:
            if not seen[e[1]]:
                heapq.heappush(heap, e)
    return total if count == n else -1


if __name__ == "__main__":
    with open(sys.argv[1]) as f:
        print(mst_weight(f.read()))
