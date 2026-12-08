"""Independent reference 2-SAT solver (iterative Kosaraju) and a
brute-force checker for small N. Deliberately written differently
from main.py so cross-checking catches real bugs, not shared ones."""

import itertools


def _node(a):
    return 2 * (abs(a) - 1) + (1 if a < 0 else 0)


def ref_solve(n, clauses):
    """clauses: iterable of (a, b). Returns True iff satisfiable."""
    nn = 2 * n
    g = [[] for _ in range(nn)]
    rg = [[] for _ in range(nn)]
    for a, b in clauses:
        if a == -b:
            continue
        na, nb = _node(a), _node(b)
        g[na ^ 1].append(nb)
        rg[nb].append(na ^ 1)
        g[nb ^ 1].append(na)
        rg[na].append(nb ^ 1)
    visited = [False] * nn
    order = []
    for s in range(nn):
        if visited[s]:
            continue
        visited[s] = True
        stack = [(s, 0)]
        while stack:
            v, i = stack[-1]
            if i < len(g[v]):
                stack[-1] = (v, i + 1)
                w = g[v][i]
                if not visited[w]:
                    visited[w] = True
                    stack.append((w, 0))
            else:
                order.append(v)
                stack.pop()
    comp = [-1] * nn
    cid = 0
    for s in reversed(order):
        if comp[s] >= 0:
            continue
        comp[s] = cid
        stack = [s]
        while stack:
            v = stack.pop()
            for w in rg[v]:
                if comp[w] < 0:
                    comp[w] = cid
                    stack.append(w)
        cid += 1
    for v in range(n):
        if comp[2 * v] == comp[2 * v + 1]:
            return False
    return True


def brute_force(n, clauses):
    """Exhaustive check for small n. Returns True iff satisfiable."""
    for values in itertools.product((False, True), repeat=n):
        ok = True
        for a, b in clauses:
            va = values[abs(a) - 1] if a > 0 else not values[abs(a) - 1]
            vb = values[abs(b) - 1] if b > 0 else not values[abs(b) - 1]
            if not (va or vb):
                ok = False
                break
        if ok:
            return True
    return False


def parse_batch(text):
    """Parse batch text into a list of (n, clauses)."""
    nums = list(map(int, text.split()))
    t = nums[0]
    p = 1
    out = []
    for _ in range(t):
        n = nums[p]
        m = nums[p + 1]
        p += 2
        clauses = []
        for _ in range(m):
            clauses.append((nums[p], nums[p + 1]))
            p += 2
        out.append((n, clauses))
    return out
