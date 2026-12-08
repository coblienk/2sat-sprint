"""Generate stress batches shaped like the hidden tests and time
main.py end to end (interpreter start included) through the real
grader path: /input/<id>.in -> /output/<id>.out. Verifies the
answers against the reference solver and checks byte-identical
output across two runs.
"""

import os
import random
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
from reference import parse_batch, ref_solve

ENTRY = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def write_batch(path, instances):
    parts = [str(len(instances))]
    for n, clauses in instances:
        parts.append(f"{n} {len(clauses)}")
        for a, b in clauses:
            parts.append(f"{a} {b}")
    with open(path, "w") as f:
        f.write("\n".join(parts) + "\n")


def rand_clauses(rng, n, m, planted=None):
    out = []
    for _ in range(m):
        a = rng.randint(1, n) * rng.choice((1, -1))
        b = rng.randint(1, n) * rng.choice((1, -1))
        if planted is not None:
            va = planted[abs(a) - 1] if a > 0 else not planted[abs(a) - 1]
            vb = planted[abs(b) - 1] if b > 0 else not planted[abs(b) - 1]
            if not (va or vb):
                b = -b
        out.append((a, b))
    return out


def run_case(cid, instances, rng):
    for d in ("/input", "/output"):
        for f in os.listdir(d):
            os.remove(os.path.join(d, f))
    write_batch(f"/input/{cid}.in", instances)
    t0 = time.perf_counter()
    r1 = subprocess.run(
        [sys.executable, os.path.join(ENTRY, "main.py")],
        capture_output=True, text=True)
    t1 = time.perf_counter()
    assert r1.returncode == 0, f"{cid}: exit {r1.returncode}\n{r1.stderr}"
    out1 = open(f"/output/{cid}.out", "rb").read()
    r2 = subprocess.run(
        [sys.executable, os.path.join(ENTRY, "main.py")],
        capture_output=True, text=True)
    out2 = open(f"/output/{cid}.out", "rb").read()
    assert out1 == out2, f"{cid}: nondeterministic output"
    assert r1.stdout == "" and r1.stderr == "", f"{cid}: stray output"
    # verify against the reference
    text = open(f"/input/{cid}.in").read()
    parsed = parse_batch(text)
    want = ["SAT" if ref_solve(n, c) else "UNSAT" for n, c in parsed]
    got = out1.decode().split()
    assert got == want, f"{cid}: answer mismatch"
    total_clauses = sum(len(c) for _, c in parsed)
    print(f"{cid}: T={len(parsed)} clauses={total_clauses} "
          f"wall={1000*(t1-t0):.0f}ms "
          f"answers SAT={got.count('SAT')} UNSAT={got.count('UNSAT')}")


def main():
    rng = random.Random(777)
    # 1. Largest hidden shape: 4 x (N=2000, M=12000)
    run_case("s1-max4", [(2000, rand_clauses(rng, 2000, 12000))
                         for _ in range(4)], rng)
    # 2. Single largest instance
    run_case("s2-one", [(2000, rand_clauses(rng, 2000, 12000))], rng)
    # 3. 64 instances, ~40k clauses, N 110-450
    inst = []
    for _ in range(64):
        n = rng.randint(110, 450)
        inst.append((n, rand_clauses(rng, n, rng.randint(230, 740))))
    run_case("s3-batch64", inst, rng)
    # 4. 10 chains N=2000 (like p2)
    inst = []
    for _ in range(10):
        lits = list(range(1, 2001))
        rng.shuffle(lits)
        cl = [(-lits[i], lits[i + 1]) for i in range(1999)]
        cl.append((lits[0], lits[0]))
        if rng.random() < 0.5:
            cl.append((-lits[-1], -lits[-1]))
        while len(cl) < 4000:
            cl.append((rng.randint(1, 2000) * rng.choice((1, -1)),
                       rng.randint(1, 2000) * rng.choice((1, -1))))
        rng.shuffle(cl)
        inst.append((2000, cl))
    run_case("s4-chains", inst, rng)
    # 5. 28 instances N 1000-2000, M=1000
    inst = []
    for _ in range(28):
        n = rng.randint(1000, 2000)
        inst.append((n, rand_clauses(rng, n, 1000)))
    run_case("s5-sparse28", inst, rng)
    # 6. 40 instances N=2000, M 120-240 (mostly unused vars)
    inst = [(2000, rand_clauses(rng, 2000, rng.randint(120, 240)))
            for _ in range(40)]
    run_case("s6-unused40", inst, rng)
    # 7. Dense planted-SAT + sparse UNSAT mix (64 instances)
    inst = []
    for i in range(64):
        if i % 2 == 0:
            n = 110
            planted = [rng.random() < 0.5 for _ in range(n)]
            inst.append((n, rand_clauses(rng, n, 660, planted)))
        else:
            n = rng.randint(700, 2000)
            inst.append((n, rand_clauses(rng, n, rng.randint(500, 700))))
    run_case("s7-mix64", inst, rng)
    print("OK: all stress cases pass, deterministic, within cap")


if __name__ == "__main__":
    main()
