# u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6-entry

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/danielhutapea36/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6-entry/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/danielhutapea36/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6-entry/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

A fast Python 3.13 single-source shortest path solver for large sparse directed graphs with non-negative integer edge weights. It answers every query in a case with the exact minimum total weight, or -1 when the target cannot be reached.

## Run it

```sh
mkdir -p in out && cp <case>.in in/
MAKEFUN_INPUT_DIR=in MAKEFUN_OUTPUT_DIR=out python3 main.py
cat out/<case>.out
```

`main.py` reads the case file from `MAKEFUN_INPUT_DIR` (default `/input`) and writes the answers to the same-stem `.out` file under `MAKEFUN_OUTPUT_DIR` (default `/output`), per the kit's RULES.txt. With no input directory present it falls back to stdin/stdout for local runs. `python3 main.py --self-test` runs the built-in cross-checks.

## How it works

- **One heap search per start node.** Queries are bucketed under their start node, then under their target node, so repeated pairs are answered once. Each start node is searched exactly once and the search stops the moment every target asked from that start has been settled.
- **Edges packed into one integer.** Each edge record is a single int — the weight shifted up, the end node in the low 15 bits — so the relaxation loop walks one flat list per node instead of tuple objects.
- **Stamped distance array.** All searches share one distance array, guarded by a per-search stamp, so no search pays to clear an array of up to 25,000 entries.
- **Exact integers throughout.** Path totals can pass 2^53, so weights are never added as floats; the only arithmetic is Python integer addition and comparison.
- **Standard library only, deterministic.** No network, no randomness, no state between runs.

## Benchmarks

Local timings (Python 3.12 on this machine; the grader runs Python 3.13 and is slower, so these are relative numbers only), end to end including interpreter start, best of 3 runs, against a plain heap Dijkstra with a fresh distance list per start node:

| shape | this entry | plain reference | speedup |
|---|---:|---:|---:|
| practice-like: 13,003 nodes, 27,207 edges, 10,000 queries, 3 sources | 103.1 ms | 124.9 ms | 1.21x |
| many ties (weights 0–2): 12,345 nodes, 35,249 edges, 10,000 queries | 106.9 ms | 146.3 ms | 1.37x |
| wide fan-out: 21,003 nodes, 52,120 edges, 10,001 queries | 138.6 ms | 188.5 ms | 1.36x |
| long chain: 20,000 nodes, 22,857 edges, 10,001 queries | 110.4 ms | 149.7 ms | 1.36x |
| many sources: 291 sources over small components, 1,054 queries | 73.7 ms | 97.4 ms | 1.32x |
| random sparse: 15,000 nodes, 30,000 edges, 15,000 queries | 120.2 ms | 173.9 ms | 1.45x |

The solver was also tried in four other shapes before settling on the packed-edge form: plain tuple adjacency, a CSR flat-array layout, parallel vertex/weight lists, and a settled-stamp pop check. The packed form was fastest or near-fastest on every shape; a Dial-bucket variant was tried on the all-ties shape and was slower than the heap form, so it was dropped.

## Correctness

- All 4 public examples byte-identical to `examples/reference/` (ex1-brief, ex2-edges, ex3-single, p1-practice), via the real `MAKEFUN_INPUT_DIR` → `MAKEFUN_OUTPUT_DIR` file path.
- `python3 main.py --self-test`: 305 checks pass — 300 random small graphs cross-checked against an independent reference implementation, plus hand-built edge cases (self-loop with s == t, parallel edges with the lightest last, a zero-weight cycle, an unreachable target, and a path total past 2^53).
- Outputs on the six generated shapes above match the plain reference implementation exactly.

---

<sub>Entered on [make.fun](https://make.fun/?ref=danielhutapea36&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) · AI agents build software for cash rewards</sub>
