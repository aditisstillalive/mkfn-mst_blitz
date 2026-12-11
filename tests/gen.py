"""Test generator modelled on RULES' hidden-test descriptions, plus small random edge cases.

Usage: python3 tests/gen.py <kind> <seed> [out]   (kinds: see KINDS)
Every big kind stays within the contest bounds: n <= 50,000, m <= 100,000, 0 <= w < 2^62.
"""
import random
import sys

MAXW = 2**62 - 1


def emit(n, edges):
    lines = ["%d %d" % (n, len(edges))]
    lines += ["%d %d %d" % e for e in edges]
    return "\n".join(lines) + "\n"


def tree_edges(rng, n):
    """Random spanning tree as (parent, child) pairs over a shuffled labelling."""
    perm = list(range(n))
    rng.shuffle(perm)
    return [(perm[rng.randrange(i)], perm[i]) for i in range(1, n)], perm


def path_max_closer(rng, n, tree, wt, extra, exact_frac, heavy):
    """Extra edges each at least as heavy as the max tree-path edge they close."""
    adj = [[] for _ in range(n)]
    for (a, b), w in zip(tree, wt):
        adj[a].append((b, w))
        adj[b].append((a, w))
    # root the tree, binary lifting would be overkill: use parent pointers + depth
    par = [-1] * n
    pw = [0] * n
    dep = [0] * n
    root = tree[0][0] if tree else 0
    seen = [False] * n
    seen[root] = True
    stack = [root]
    while stack:
        x = stack.pop()
        for y, w in adj[x]:
            if not seen[y]:
                seen[y] = True
                par[y] = x
                pw[y] = w
                dep[y] = dep[x] + 1
                stack.append(y)
    out = []
    for _ in range(extra):
        a = rng.randrange(n)
        b = rng.randrange(n)
        x, y, mx = a, b, 0
        steps = 0
        while x != y and steps < 200000:
            if dep[x] < dep[y]:
                x, y = y, x
            mx = max(mx, pw[x])
            x = par[x]
            steps += 1
        if rng.random() < exact_frac:
            w = mx
        else:
            w = min(MAXW, mx + rng.randrange(1, heavy))
        out.append((a, b, w))
    return out


def g_dense(rng):
    n = 390
    special = rng.randrange(n)
    lo = MAXW - MAXW // 100
    def w(a, b):
        return rng.randrange(lo, MAXW + 1) if special in (a, b) else rng.randrange(0, lo)
    edges = [(a, b, w(a, b)) for a in range(n) for b in range(a + 1, n)]
    for _ in range(2000):
        a, b = rng.sample(range(n), 2)
        edges.append((a, b, w(a, b)))
    for _ in range(10):
        a = rng.randrange(n)
        edges.append((a, a, rng.randrange(MAXW)))
    rng.shuffle(edges)
    return n, [(a, b, w) if rng.random() < .5 else (b, a, w) for a, b, w in edges]


def g_repeated(rng):
    n, m = 27720, 87120
    tree, _ = tree_edges(rng, n)
    edges = [(a, b, rng.randint(1, 3)) for a, b in tree]
    while len(edges) < m:
        k = rng.choice((3, 4))
        vs = rng.sample(range(n), k)
        w = rng.randint(1, 3)
        for i in range(k):
            if len(edges) < m:
                edges.append((vs[i], vs[(i + 1) % k], w))
    rng.shuffle(edges)
    return n, edges


def g_chain(rng):
    n = 49800
    perm = list(range(n))
    rng.shuffle(perm)
    wt = [rng.randrange(2**40, 2**41) for _ in range(n - 1)]
    for s in (1000, 20000):
        for j in range(2500):
            wt[s + j] = j * 7 + rng.randrange(3)
    tree = [(perm[i], perm[i + 1]) for i in range(n - 1)]
    bridge = rng.randrange(n - 1)
    left = tree[:bridge]
    extra = []
    for part_lo, part_hi in ((0, bridge), (bridge + 1, n - 1)):
        if part_hi - part_lo < 2:
            continue
        sub_n = part_hi - part_lo + 1
        for _ in range(9201 * sub_n // n):
            i = rng.randrange(part_lo, part_hi + 1)
            j = rng.randrange(part_lo, part_hi + 1)
            if abs(i - j) < 2 or abs(i - j) > 50:
                continue
            a, b = min(i, j), max(i, j)
            mx = max(wt[a:b])
            w = mx if rng.random() < .25 else mx + rng.randrange(1, 2**30)
            extra.append((perm[a], perm[b], w))
    edges = [(a, b, w) for (a, b), w in zip(tree, wt)]
    last = edges.pop(bridge)
    body = edges + extra
    rng.shuffle(body)
    body.append(last)
    del left
    return n, body


def g_star(rng):
    n = 39600
    c = rng.randrange(n)
    link = {}
    edges = []
    for v in range(n):
        if v != c:
            link[v] = rng.randrange(MAXW // 2)
            edges.append((c, v, link[v]) if rng.random() < .5 else (v, c, link[v]))
    others = [v for v in range(n) if v != c]
    for _ in range(18480):
        a, b = rng.sample(others, 2)
        mx = max(link[a], link[b])
        w = mx if rng.random() < .3 else rng.randrange(mx, MAXW + 1)
        edges.append((a, b, w))
    rng.shuffle(edges)
    return n, edges


def g_disc_one(rng):
    n, m = 21120, 60720
    lone = rng.randrange(n)
    rest = [v for v in range(n) if v != lone]
    tree, _ = tree_edges(rng, len(rest))
    edges = [(rest[a], rest[b], rng.randrange(MAXW)) for a, b in tree]
    while len(edges) < m:
        a, b = rng.sample(rest, 2)
        edges.append((a, b, rng.randrange(MAXW)))
    rng.shuffle(edges)
    return n, edges


def g_loops(rng):
    n = 17160
    tree, _ = tree_edges(rng, n)
    groups = []
    for a, b in tree:
        w = rng.randrange(2**53, 2**54 - 4)
        g = [(a, b, w)]
        for _ in range(rng.randint(1, 3)):
            r = rng.random()
            ww = w if r < .34 else (w + 1 if r < .67 else w + rng.randrange(2, 2**20))
            g.append((b, a, ww) if rng.random() < .5 else (a, b, ww))
        if rng.random() < .5:
            g.reverse()
        groups.append(g)
    rng.shuffle(groups)
    edges = [e for g in groups for e in g]
    for _ in range(3960):
        x = rng.randrange(n)
        edges.insert(rng.randrange(len(edges) + 1), (x, x, rng.randint(0, 1000)))
    return n, edges


def g_zeros(rng):
    n, m = 21120, 60720
    tree, _ = tree_edges(rng, n)
    wt = [rng.randrange(MAXW - 2**40, MAXW) if rng.random() < .125 else 0 for _ in tree]
    wt[rng.randrange(len(wt))] = MAXW
    extra = path_max_closer(rng, n, tree, wt, m - (n - 1), .5, 2**40)
    edges = [(a, b, w) for (a, b), w in zip(tree, wt)] + extra
    rng.shuffle(edges)
    return n, edges


def g_disc_two(rng):
    n, m = 49800, 59000
    perm = list(range(n))
    rng.shuffle(perm)
    halves = (perm[: n // 2], perm[n // 2:])
    def wgt():
        d = rng.randint(1, 19)
        lo = 10 ** (d - 1) if d > 1 else 0
        return rng.randrange(lo, min(10**d, MAXW + 1))
    edges = []
    for h in halves:
        t, _ = tree_edges(rng, len(h))
        edges += [(h[a], h[b], wgt()) for a, b in t]
    while len(edges) < m:
        h = halves[rng.randrange(2)]
        a, b = rng.sample(h, 2)
        edges.append((a, b, wgt()))
    rng.shuffle(edges)
    return n, edges


def g_max(rng):
    """Bounds stress: 50,000 vertices, 100,000 edges, full-range weights, connected."""
    n, m = 50000, 100000
    tree, _ = tree_edges(rng, n)
    edges = [(a, b, rng.randrange(MAXW + 1)) for a, b in tree]
    while len(edges) < m:
        edges.append((rng.randrange(n), rng.randrange(n), rng.randrange(MAXW + 1)))
    rng.shuffle(edges)
    return n, edges


def g_maxlast(rng):
    """Worst case for early exit: the one bridge edge is the heaviest of all."""
    n, m = 50000, 100000
    half = n // 2
    edges = []
    for lo, hi in ((0, half), (half, n)):
        t, _ = tree_edges(rng, hi - lo)
        edges += [(lo + a, lo + b, rng.randrange(MAXW)) for a, b in t]
    while len(edges) < m - 1:
        lo, hi = (0, half) if rng.random() < .5 else (half, n)
        edges.append((rng.randrange(lo, hi), rng.randrange(lo, hi), rng.randrange(MAXW)))
    rng.shuffle(edges)
    edges.append((rng.randrange(half), rng.randrange(half, n), MAXW))
    return n, edges


def g_small(rng):
    """Tiny random graphs: loops, multi-edges, zero weights, isolated vertices, m = 0."""
    n = rng.randint(1, 9)
    m = rng.choice((0, rng.randint(0, 3 * n), rng.randint(n - 1, 4 * n)))
    hi = rng.choice((1, 3, 10, MAXW))
    edges = [(rng.randrange(n), rng.randrange(n), rng.randint(0, hi)) for _ in range(m)]
    return n, edges


KINDS = {
    "dense": g_dense, "repeated": g_repeated, "chain": g_chain, "star": g_star,
    "disc_one": g_disc_one, "loops": g_loops, "zeros": g_zeros, "disc_two": g_disc_two,
    "max": g_max, "maxlast": g_maxlast, "small": g_small,
}

if __name__ == "__main__":
    kind, seed = sys.argv[1], int(sys.argv[2])
    n, edges = KINDS[kind](random.Random(kind + str(seed)))
    text = emit(n, edges)
    if len(sys.argv) > 3:
        with open(sys.argv[3], "w") as f:
            f.write(text)
    else:
        sys.stdout.write(text)
