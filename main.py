# MST Blitz entry: total weight of a minimum spanning tree, or -1 if disconnected.
# Reads the one file in /input, writes /output/<same id>.out.
# Pass 1: Kruskal over a key-sorted edge order with an iterative union-find.
import os
import sys


def solve(data):
    vals = list(map(int, data.split()))
    n = vals[0]
    m = vals[1]
    if n == 1:
        return 0
    if m < n - 1:
        return -1
    U = vals[2::3]
    V = vals[3::3]
    W = vals[4::3]
    order = sorted(range(m), key=W.__getitem__)
    parent = list(range(n))
    need = n - 1
    total = 0
    for i in order:
        a = U[i]
        while parent[a] != a:
            parent[a] = a = parent[parent[a]]
        b = V[i]
        while parent[b] != b:
            parent[b] = b = parent[parent[b]]
        if a != b:
            parent[a] = b
            total += W[i]
            need -= 1
            if not need:
                return total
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
