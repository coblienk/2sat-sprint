"""Randomised correctness tests for main.py.

Generates batches of many shapes (uniform random near the threshold,
chains, dense-SAT built around a hidden assignment, sparse-UNSAT with
a hidden contradiction, units/tautologies/repeats, hand-made edge
cases) and checks main.solve_all against the independent Kosaraju
reference, and against brute force for small N. Also checks that
two runs give byte-identical output.
"""

import random
import sys

sys.path.insert(0, __file__.rsplit("/", 2)[0])
sys.path.insert(0, __file__.rsplit("/", 1)[0])

import main as M
from reference import brute_force, parse_batch, ref_solve


def rand_instance(rng, n, m, style="uniform"):
    clauses = []
    if style == "uniform":
        for _ in range(m):
            a = rng.randint(1, n) * rng.choice((1, -1))
            b = rng.randint(1, n) * rng.choice((1, -1))
            clauses.append((a, b))
    elif style == "planted-sat":
        assign = [rng.random() < 0.5 for _ in range(n)]
        for _ in range(m):
            a = rng.randint(1, n) * rng.choice((1, -1))
            b = rng.randint(1, n) * rng.choice((1, -1))
            va = assign[abs(a) - 1] if a > 0 else not assign[abs(a) - 1]
            vb = assign[abs(b) - 1] if b > 0 else not assign[abs(b) - 1]
            if not (va or vb):
                b = -b
            clauses.append((a, b))
    elif style == "chain":
        # x1 -> x2 -> ... -> xn, plus a unit on x1 and maybe a
        # closing clause making it UNSAT.
        lits = list(range(1, n + 1))
        rng.shuffle(lits)
        for i in range(n - 1):
            clauses.append((-lits[i], lits[i + 1]))
        clauses.append((lits[0], lits[0]))  # unit: x1 true
        if rng.random() < 0.5:
            clauses.append((-lits[-1], -lits[-1]))  # unit: xn false
        while len(clauses) < m:
            a = rng.randint(1, n) * rng.choice((1, -1))
            b = rng.randint(1, n) * rng.choice((1, -1))
            clauses.append((a, b))
        rng.shuffle(clauses)
    elif style == "units-taut":
        for _ in range(m):
            r = rng.random()
            if r < 0.3:
                v = rng.randint(1, n)
                clauses.append((v, v))  # unit
            elif r < 0.5:
                v = rng.randint(1, n)
                clauses.append((v, -v))  # tautology
            elif r < 0.6 and clauses:
                clauses.append(rng.choice(clauses))  # repeat
            else:
                a = rng.randint(1, n) * rng.choice((1, -1))
                b = rng.randint(1, n) * rng.choice((1, -1))
                clauses.append((a, b))
    return clauses


def batch_text(instances):
    parts = [str(len(instances))]
    for n, clauses in instances:
        parts.append(f"{n} {len(clauses)}")
        for a, b in clauses:
            parts.append(f"{a} {b}")
    return "\n".join(parts) + "\n"


def check_batch(instances, tag):
    text = batch_text(instances)
    nums = list(map(int, text.split()))
    got = M.solve_all(nums)
    got2 = M.solve_all(list(nums))
    assert got == got2, f"{tag}: nondeterministic!"
    assert len(got) == len(instances), f"{tag}: wrong line count"
    for (n, clauses), g in zip(instances, got):
        want = ref_solve(n, clauses)
        assert (g == "SAT") == want, (
            f"{tag}: n={n} m={len(clauses)} got {g} want "
            f"{'SAT' if want else 'UNSAT'} clauses={clauses[:8]}"
        )
        if n <= 16:
            bf = brute_force(n, clauses)
            assert bf == want, f"{tag}: reference disagrees with brute force"
    return len(instances)


def main():
    rng = random.Random(20261208)
    total = 0
    # 1. Exhaustive-ish small random batches, brute-forced too.
    for trial in range(300):
        t = rng.randint(1, 8)
        inst = []
        for _ in range(t):
            n = rng.randint(1, 12)
            m = rng.randint(1, 40)
            style = rng.choice(["uniform", "planted-sat", "units-taut"])
            inst.append((n, rand_instance(rng, n, m, style)))
        total += check_batch(inst, f"small-{trial}")
    # 2. Medium random near the threshold (reference only).
    for trial in range(60):
        t = rng.randint(1, 10)
        inst = []
        for _ in range(t):
            n = rng.randint(50, 600)
            m = int(n * rng.uniform(0.5, 1.6))
            style = rng.choice(["uniform", "planted-sat", "chain", "units-taut"])
            inst.append((n, rand_instance(rng, n, m, style)))
        total += check_batch(inst, f"medium-{trial}")
    # 3. Large shapes like the hidden tests.
    for trial in range(12):
        inst = []
        for _ in range(4):
            inst.append((2000, rand_instance(rng, 2000, 12000, "uniform")))
        total += check_batch(inst, f"large-{trial}")
    for trial in range(8):
        inst = []
        for _ in range(10):
            inst.append((2000, rand_instance(rng, 2000, 4000, "chain")))
        total += check_batch(inst, f"chains-{trial}")
    # 4. Hand-made edge cases.
    edge = [
        (1, [(1, 1)]),                      # SAT
        (1, [(-1, -1)]),                    # SAT
        (1, [(1, 1), (-1, -1)]),            # UNSAT
        (1, [(1, -1)]),                     # SAT (tautology)
        (2, [(1, 1)]),                      # SAT, unused var
        (2000, [(2000, 2000)]),             # SAT, max literal
        (2000, [(2000, 2000), (-2000, -2000)]),  # UNSAT
        (2, [(1, 2), (1, -2), (-1, 2), (-1, -2)]),  # UNSAT (sample 2)
        (3, [(1, 2), (-1, 3), (-2, -3), (2, 3)]),   # SAT (sample 1)
        (5, [(1, 1), (1, 1), (2, -2), (3, 3), (-3, -3)]),  # UNSAT
        (3, [(1, 2), (2, 3), (3, 1), (-1, -2), (-2, -3), (-3, -1)]),  # UNSAT cycle
    ]
    total += check_batch(edge, "edge")
    print(f"OK: {total} instances checked, all match the reference "
          f"(and brute force where n <= 16)")


if __name__ == "__main__":
    main()
