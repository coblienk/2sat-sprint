#!/usr/bin/env python3
"""Fast 2-SAT solver for the make.fun 64-Instance 2-SAT Sprint.

Reads a batch of 2-SAT instances and writes SAT/UNSAT, one line per
instance, in input order.

Grader mode (make.fun): reads the single /input/<id>.in file and writes
/output/<id>.out. Standard input is closed and standard output is not
read there, so the program must use the files.
Sample mode (the brief's check): when /input holds no .in file, reads
standard input and writes the answers to standard output.

Method: implication graph + iterative Tarjan strongly-connected
components. A formula is unsatisfiable iff some variable and its
negation land in the same component. Tarjan is fully iterative, so
implication chains of any depth (well past the default recursion
limit) are safe. Two build paths, picked per instance: a direct
list-of-lists graph when clauses are plentiful, and a lazy graph
that only materialises nodes with edges when the instance is sparse
(most variables unused). Standard library only.
"""

import gc
import os
import sys

_EMPTY = ()


def solve_all(nums):
    """nums: flat list of ints. Returns list of 'SAT'/'UNSAT' strings."""
    t = nums[0]
    p = 1
    out = []
    luts = {}
    for _ in range(t):
        n = nums[p]
        m = nums[p + 1]
        p += 2
        # Literal -> node: +v is 2*(v-1), -v is 2*(v-1)+1, so a
        # node's negation is node ^ 1. One lookup table per N,
        # cached across instances (many share N).
        lut = luts.get(n)
        if lut is None:
            lut = [0] * (2 * n + 1)
            off = n
            for v in range(1, n + 1):
                lut[off + v] = (v - 1) << 1
                lut[off - v] = ((v - 1) << 1) | 1
            luts[n] = lut
        off = n
        if m < n:
            out.append("SAT" if _solve_sparse(nums, p, m, lut, off, n)
                       else "UNSAT")
        else:
            out.append("SAT" if _solve_dense(nums, p, m, lut, off, n)
                       else "UNSAT")
        p += 2 * m
    return out


def _solve_dense(nums, p, m, lut, off, n):
    """Dense path: every node gets a list; Tarjan visits all nodes."""
    nn = n << 1
    g = [[] for _ in range(nn)]
    for _ in range(m):
        a = nums[p]
        b = nums[p + 1]
        p += 2
        if a == -b:
            continue  # tautology: always true
        av = lut[a + off]
        bv = lut[b + off]
        if a == b:
            g[av ^ 1].append(av)  # unit clause: not a -> a
        else:
            g[av ^ 1].append(bv)
            g[bv ^ 1].append(av)
    return _is_sat(g)


def _solve_sparse(nums, p, m, lut, off, n):
    """Sparse path: only nodes with edges get a list, and Tarjan
    only starts from those nodes. Isolated variables can never be
    in a conflict (their component is a singleton with no edges)."""
    nn = n << 1
    g = [None] * nn
    active = []
    for _ in range(m):
        a = nums[p]
        b = nums[p + 1]
        p += 2
        if a == -b:
            continue  # tautology: always true
        av = lut[a + off]
        bv = lut[b + off]
        if a == b:
            u = av ^ 1
            row = g[u]
            if row is None:
                row = g[u] = []
                active.append(u)
            row.append(av)
        else:
            u = av ^ 1
            row = g[u]
            if row is None:
                row = g[u] = []
                active.append(u)
            row.append(bv)
            u = bv ^ 1
            row = g[u]
            if row is None:
                row = g[u] = []
                active.append(u)
            row.append(av)
    return _is_sat_sparse(g, active)


def _is_sat(g):
    """Iterative Tarjan over all nodes, with early exit as soon as
    a component closes containing a variable and its negation."""
    nn = len(g)
    index = [-1] * nn
    low = [0] * nn
    onstk = bytearray(nn)
    comp = [-1] * nn
    itpos = [0] * nn
    st = []
    cnt = 0
    for s in range(nn):
        if index[s] >= 0:
            continue
        dfs = [s]
        index[s] = low[s] = cnt
        cnt += 1
        st.append(s)
        onstk[s] = 1
        v = s
        gv = g[s]
        while dfs:
            i = itpos[v]
            if i < len(gv):
                itpos[v] = i + 1
                w = gv[i]
                iw = index[w]
                if iw < 0:
                    index[w] = low[w] = cnt
                    cnt += 1
                    st.append(w)
                    onstk[w] = 1
                    dfs.append(w)
                    v = w
                    gv = g[w]
                elif onstk[w] and iw < low[v]:
                    low[v] = iw
            else:
                dfs.pop()
                done = v
                if dfs:
                    par = dfs[-1]
                    lv = low[done]
                    if lv < low[par]:
                        low[par] = lv
                    v = par
                    gv = g[par]
                if low[done] == index[done]:
                    cid = index[done]
                    while True:
                        w = st.pop()
                        onstk[w] = 0
                        comp[w] = cid
                        if comp[w ^ 1] == cid:
                            return False
                        if w == done:
                            break
    return True


def _is_sat_sparse(g, active):
    """Same Tarjan, but only over nodes that have edges (nodes with
    no outgoing list are treated as having no neighbours)."""
    nn = len(g)
    index = [-1] * nn
    low = [0] * nn
    onstk = bytearray(nn)
    comp = [-1] * nn
    itpos = [0] * nn
    st = []
    cnt = 0
    for s in active:
        if index[s] >= 0:
            continue
        dfs = [s]
        index[s] = low[s] = cnt
        cnt += 1
        st.append(s)
        onstk[s] = 1
        v = s
        gv = g[s]
        while dfs:
            i = itpos[v]
            if i < len(gv):
                itpos[v] = i + 1
                w = gv[i]
                iw = index[w]
                if iw < 0:
                    index[w] = low[w] = cnt
                    cnt += 1
                    st.append(w)
                    onstk[w] = 1
                    dfs.append(w)
                    v = w
                    gw = g[w]
                    gv = gw if gw is not None else _EMPTY
                elif onstk[w] and iw < low[v]:
                    low[v] = iw
            else:
                dfs.pop()
                done = v
                if dfs:
                    par = dfs[-1]
                    lv = low[done]
                    if lv < low[par]:
                        low[par] = lv
                    v = par
                    gw = g[par]
                    gv = gw if gw is not None else _EMPTY
                if low[done] == index[done]:
                    cid = index[done]
                    while True:
                        w = st.pop()
                        onstk[w] = 0
                        comp[w] = cid
                        if comp[w ^ 1] == cid:
                            return False
                        if w == done:
                            break
    return True


def main():
    gc.disable()
    in_path = None
    out_path = None
    try:
        names = sorted(n for n in os.listdir("/input") if n.endswith(".in"))
        if names:
            in_path = "/input/" + names[0]
            out_path = "/output/" + names[0][:-3] + ".out"
    except OSError:
        pass
    if in_path is not None:
        with open(in_path, "rb") as f:
            data = f.read()
    else:
        data = sys.stdin.buffer.read()
    nums = list(map(int, data.split()))
    ans = solve_all(nums)
    text = "\n".join(ans) + "\n"
    if out_path is not None:
        os.makedirs("/output", exist_ok=True)
        with open(out_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
