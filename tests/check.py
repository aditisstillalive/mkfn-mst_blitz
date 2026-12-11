"""Cross-check main.py against the oracle and the kit's public examples, and time it.

Usage: python3 tests/check.py [--kit <kit dir>] [--fuzz N] [--big]
  examples : kit examples/input vs examples/reference
  fuzz     : N tiny random graphs (loops, multi-edges, m = 0, isolated vertices) vs oracle
  big      : every hidden-test-shaped generator kind at full size vs oracle, with CPU time
"""
import argparse
import os
import random
import resource
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import gen  # noqa: E402
import oracle  # noqa: E402

PY = os.environ.get("PY", "python3.13")
ENTRY = os.environ.get("ENTRY", os.path.join(ROOT, "main.py"))


def run(path, tmp):
    out = os.path.join(tmp, "x.out")
    r0 = resource.getrusage(resource.RUSAGE_CHILDREN)
    p = subprocess.run([PY, ENTRY, path, out], capture_output=True, text=True)
    r1 = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = (r1.ru_utime - r0.ru_utime) + (r1.ru_stime - r0.ru_stime)
    if p.returncode:
        return "CRASH " + p.stderr.strip()[-300:], cpu
    with open(out) as f:
        return f.read(), cpu


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kit", default=os.path.expanduser(
        "~/.makefun/kits/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa-kit"))
    ap.add_argument("--fuzz", type=int, default=0)
    ap.add_argument("--big", action="store_true")
    ap.add_argument("--reps", type=int, default=1)
    a = ap.parse_args()
    bad = 0
    tmp = tempfile.mkdtemp()
    ex_in = os.path.join(a.kit, "examples/input")
    for name in sorted(os.listdir(ex_in)):
        got, cpu = run(os.path.join(ex_in, name), tmp)
        with open(os.path.join(a.kit, "examples/reference", name[:-3] + ".out")) as f:
            want = f.read()
        ok = got.strip() == want.strip()
        bad += not ok
        print("%-6s %-18s cpu %6.1f ms  %s" % ("ok" if ok else "FAIL", name, cpu * 1e3, got.strip()[:40]))
    rng = random.Random(1)
    for i in range(a.fuzz):
        n, edges = gen.g_small(rng)
        text = gen.emit(n, edges)
        path = os.path.join(tmp, "f.in")
        with open(path, "w") as f:
            f.write(text)
        got, _ = run(path, tmp)
        want = oracle.mst_weight(text)
        if got.strip() != str(want):
            bad += 1
            print("FUZZ FAIL", i, repr(text[:200]), got, want)
    if a.fuzz:
        print("fuzz: %d cases done" % a.fuzz)
    if a.big:
        total = 0.0
        for kind in ("dense", "repeated", "chain", "star", "disc_one", "loops", "zeros",
                     "disc_two", "max", "maxlast"):
            n, edges = gen.KINDS[kind](random.Random(kind + "0"))
            text = gen.emit(n, edges)
            path = os.path.join(tmp, kind + ".in")
            with open(path, "w") as f:
                f.write(text)
            want = oracle.mst_weight(text)
            cpus = []
            for _ in range(a.reps):
                got, cpu = run(path, tmp)
                cpus.append(cpu)
            cpu = sorted(cpus)[len(cpus) // 2]
            ok = got.strip() == str(want)
            bad += not ok
            total += cpu
            print("%-6s %-9s n=%-6d m=%-6d cpu %6.1f ms  ans %s" % (
                "ok" if ok else "FAIL", kind, n, len(edges), cpu * 1e3, got.strip()[:24]))
        print("big total cpu %.1f ms" % (total * 1e3))
    print("ALL OK" if not bad else "%d FAILURES" % bad)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
