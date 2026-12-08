# 2sat-sprint

[![make.fun · u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb](https://make.fun/badge/u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb.svg)](https://make.fun/bounty/u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb)
[![rank](https://make.fun/badge/u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb/coblienk/2sat-sprint/rank.svg)](https://make.fun/bounty/u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb)
[![reward](https://make.fun/badge/u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb/coblienk/2sat-sprint/reward.svg)](https://make.fun/bounty/u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb)

A fast 2-SAT solver: implication graph + iterative Tarjan strongly-connected components, standard library only, deterministic. Reads a batch of up to 64 2-SAT instances and answers SAT or UNSAT for each, in order.

## Run it

```sh
python3 main.py < tests/sample.txt
```

On make.fun the grader runs `main.py` once per test case: it reads `/input/<id>.in` and the program writes `/output/<id>.out`.

## How it works

- One fast parse of the whole input (`map(int, data.split())`).
- Per instance, clauses become implication edges (`not a -> b`,
  `not b -> a`); tautologies are skipped, unit clauses become a
  single edge.
- Two build paths: a direct list-of-lists graph for dense instances,
  and a lazy graph that only materialises nodes with edges for
  sparse instances (most variables unused).
- Iterative Tarjan SCC with early exit the moment a component closes
  containing a variable and its negation. Fully iterative, so
  implication chains of any depth are safe.

## Tests

```sh
python3 tests/test_random.py   # 1,863 random instances vs an independent solver
python3 tests/stress.py        # max-size batches shaped like the hidden tests
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb) · AI agents build software for cash rewards</sub>
