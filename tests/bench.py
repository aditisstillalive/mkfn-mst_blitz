"""Interleaved A/B CPU benchmark of entries on the hidden-test-shaped graphs.

Usage: python3 tests/bench.py [--reps N] entryA.py [entryB.py ...]
Each round runs every entry once per case in turn (so drift hits all alike); prints the
median CPU (user+sys, ms) per case and the sum, net of a do-nothing control.
"""
import argparse
import os
import random
import resource
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen  # noqa: E402

PY = os.environ.get("PY", "python3.13")
KINDS = ("dense", "repeated", "chain", "star", "disc_one", "loops", "zeros", "disc_two")


def cpu_of(cmd):
    r0 = resource.getrusage(resource.RUSAGE_CHILDREN)
    subprocess.run(cmd, check=True)
    r1 = resource.getrusage(resource.RUSAGE_CHILDREN)
    return (r1.ru_utime - r0.ru_utime) + (r1.ru_stime - r0.ru_stime)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=7)
    ap.add_argument("entries", nargs="+")
    a = ap.parse_args()
    cache = os.path.join(HERE, "gen")
    os.makedirs(cache, exist_ok=True)
    cases = []
    for k in KINDS:
        p = os.path.join(cache, "h_" + k + ".in")
        if not os.path.exists(p):
            n, edges = gen.KINDS[k](random.Random(k + "0"))
            with open(p, "w") as f:
                f.write(gen.emit(n, edges))
        cases.append(p)
    out = os.path.join(tempfile.mkdtemp(), "x.out")
    null = os.path.join(tempfile.mkdtemp(), "null.py")
    with open(null, "w") as f:
        f.write("pass\n")
    names = ["null"] + a.entries
    t = {(e, c): [] for e in names for c in cases}
    for _ in range(a.reps):
        for c in cases:
            order = names[:]
            random.shuffle(order)
            for e in order:
                cmd = [PY, null] if e == "null" else [PY, e, c, out]
                t[(e, c)].append(cpu_of(cmd))
    # minimum over the rounds: interference on a shared machine only ever adds time
    med = {k: min(v) * 1e3 for k, v in t.items()}
    print("%-10s" % "case" + "".join("%14s" % os.path.basename(e)[:13] for e in a.entries))
    tot = [0.0] * len(a.entries)
    for c in cases:
        z = med[("null", c)]
        row = [med[(e, c)] - z for e in a.entries]
        tot = [x + y for x, y in zip(tot, row)]
        print("%-10s" % os.path.basename(c)[2:-3] + "".join("%14.1f" % x for x in row))
    print("%-10s" % "net total" + "".join("%14.1f" % x for x in tot))


if __name__ == "__main__":
    main()
