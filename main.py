# MST Blitz entry: total weight of a minimum spanning tree, or -1 if disconnected.
# Reads the one file in /input, writes /output/<same id>.out.
# Kruskal: edges index-sorted by exact integer weight (Python ints: no float or 64-bit
# overflow), union-find with union by size and path halving, and after every edge both
# endpoints re-pointed at their root so later finds on them are one step.
# Pass-2 notes (measured, then dropped): a C-level filter between blocks (filter-Kruskal)
# was slower, since a map/compress pass costs about half an interpreted loop step per edge;
# float sort keys were slower too, once the exactness check for weights >= 2^53 is paid.
import os
import sys

# Every large list stays referenced here until os._exit at the end, so none is ever
# freed: dropping ~400k small objects one by one is pure CPU cost.
HOLD = []


def solve(data):
    toks = data.split()
    HOLD.append(toks)
    n = int(toks[0])
    m = int(toks[1])
    if n == 1:
        return 0
    if m < n - 1:
        return -1
    U = list(map(int, toks[2::3]))
    V = list(map(int, toks[3::3]))
    HOLD.append(U)
    HOLD.append(V)
    # a vertex on no edge disconnects the graph: C-level set check, no sort needed
    seen = set(U)
    seen.update(V)
    HOLD.append(seen)
    if len(seen) < n:
        return -1
    W = list(map(int, toks[4::3]))
    HOLD.append(W)
    P = list(range(n))
    S = [1] * n
    HOLD.append(P)
    HOLD.append(S)
    total = 0
    order = sorted(range(m), key=W.__getitem__)
    HOLD.append(order)
    for i in order:
        u = U[i]
        v = V[i]
        a = P[u]
        b = P[v]
        if a == b:
            continue
        while a != P[a]:
            P[a] = a = P[P[a]]
        while b != P[b]:
            P[b] = b = P[P[b]]
        if a != b:
            sa = S[a]
            sb = S[b]
            s = sa + sb
            total += W[i]
            if s == n:  # the merged component spans every vertex: tree complete
                return total
            if sa > sb:
                P[b] = P[u] = P[v] = a
                S[a] = s
            else:
                P[a] = P[u] = P[v] = b
                S[b] = s
        else:
            P[u] = P[v] = a
    return -1


def main():
    if len(sys.argv) == 3:
        src, dst = sys.argv[1], sys.argv[2]
    else:
        name = os.listdir("/input")[0]
        src = "/input/" + name
        dst = "/output/" + name[:-3] + ".out"
    with open(src, "rb") as f:
        data = f.read()
    with open(dst, "w") as f:
        f.write("%d\n" % solve(data))


main()
# The answer file is closed above; skip interpreter teardown (freeing every token and
# int object one by one), which measured ~15% of the entry's own CPU on large graphs.
os._exit(0)
