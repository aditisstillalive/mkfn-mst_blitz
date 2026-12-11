# MST Blitz — fastest minimum spanning tree in Python 3.13

[![bounty](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/aditisstillalive/mkfn-mst_blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/aditisstillalive/mkfn-mst_blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

Entry for the make.fun bounty [Minimum Spanning Tree Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa).

`main.py` reads the one graph in `/input`, writes the total weight of a minimum spanning tree
(or `-1` if the graph is disconnected) to `/output/<id>.out`. Standard library only.
Locally: `python3.13 main.py <graph.in> <answer.out>`.

## Tests

- `tests/oracle.py` — slow lazy-Prim oracle on exact integers (a different algorithm from the entry).
- `tests/gen.py` — generators shaped like each hidden test the rules describe, plus tiny random edge cases.
- `tests/check.py --fuzz 300 --big` — kit examples, fuzz vs oracle, full-size shapes with CPU time.
