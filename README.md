# MST Blitz — fastest minimum spanning tree in Python 3.13

[![bounty](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/aditisstillalive/mkfn-mst_blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/aditisstillalive/mkfn-mst_blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

Entry for the make.fun bounty [Minimum Spanning Tree Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa).

`main.py` reads the one graph in `/input`, writes the total weight of a minimum spanning tree
(or `-1` if the graph is disconnected) to `/output/<id>.out`. Standard library only.
Locally: `python3.13 main.py <graph.in> <answer.out>`.

## How it works

Plain Python 3.13 (the rules forbid ctypes/native code), tuned for CPU time:

1. `bytes.split()` + `map(int, …)` on strided slices: all parsing stays in C.
2. A vertex on no edge ⇒ `-1` straight away (C-level `set` of endpoints), no sort, no loop.
3. Kruskal over `sorted(range(m), key=W.__getitem__)` on exact Python ints (weights up to 2^62,
   totals past 2^63 — no floats, no 64-bit overflow).
4. Union-find with union by size and path halving; after each edge both endpoints are re-pointed
   at their root; stops as soon as a merged component holds all n vertices.
5. Large lists are kept referenced until `os._exit(0)` after the answer file is closed, so the
   interpreter never spends CPU freeing ~400k objects.

Measured and dropped: filter-Kruskal (C-level `compress` passes between blocks) and float sort
keys — both slower in CPython 3.13 once their extra passes are paid.

On the hidden-test shapes (`tests/bench.py`, net of a do-nothing run) pass 2 uses ~13% less CPU
than the plain Kruskal of pass 1; a bounds-maximum graph (50k vertices, 100k edges) runs in
~0.26–0.37 s wall in the pinned `python:3.13-slim` image against a ≥1.05 s cap.

## Tests

- `tests/oracle.py` — slow lazy-Prim oracle on exact integers (a different algorithm from the entry).
- `tests/gen.py` — generators shaped like each hidden test the rules describe, plus tiny random edge cases.
- `tests/check.py --fuzz 1000 --big` — kit examples, fuzz vs oracle, full-size shapes with CPU time.
- `tests/bench.py A.py B.py` — interleaved A/B CPU benchmark on the eight hidden-test shapes.
