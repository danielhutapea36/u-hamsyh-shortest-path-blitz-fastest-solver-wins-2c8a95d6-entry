#!/usr/bin/env python3
"""Single-source shortest path solver for the Shortest Path Blitz bounty.

Reads one case and writes one answer per query: the least total weight of a
directed path from s to t, or -1 when t cannot be reached from s.

Input contract (see the kit's RULES.txt): the case lives in a file under the
input directory (MAKEFUN_INPUT_DIR, default /input) and the answers go to a
file of the same stem with a .out suffix under the output directory
(MAKEFUN_OUTPUT_DIR, default /output). Standard input is closed under the
grader, so the file path is the only channel that counts; a stdin/stdout
fallback exists only for local runs where no input directory is present.

Method, in one paragraph: every query is bucketed under its start node, and
each start node is searched exactly once with a binary-heap Dijkstra that
stops as soon as every target asked from that start has been settled. Edge
records are packed into a single integer (weight shifted up, end node in the
low bits), so the relaxation loop touches one flat list per node instead of
tuple objects. Distances live in one array shared by all searches, guarded
by a per-search stamp so no search pays to clear the array. All arithmetic
is exact Python integers: path totals can pass 2**53, so floats are never
used. Only the standard library is used, and the program is deterministic.
"""

import heapq
import os
import sys

INF = 1 << 62


def solve_numbers(nums):
    """Solve one case from a flat list of ints; return the answer lines."""
    n = nums[0]
    m = nums[1]
    q = nums[2]

    # Packed edge records: (weight << 15) | end node. Node ids are below
    # 25000, so 15 low bits hold any of them and the weight rides above.
    adj = [[] for _ in range(n)]
    k = 3
    for _ in range(m):
        u = nums[k]
        v = nums[k + 1]
        w = nums[k + 2]
        k += 3
        adj[u].append((w << 15) | v)

    # Bucket queries under their start node, then under their target node,
    # so repeated (s, t) pairs are answered once and written everywhere.
    by_start = {}
    for qi in range(q):
        s = nums[k]
        t = nums[k + 1]
        k += 2
        targets = by_start.get(s)
        if targets is None:
            by_start[s] = {t: [qi]}
        else:
            slots = targets.get(t)
            if slots is None:
                targets[t] = [qi]
            else:
                slots.append(qi)

    answers = [-1] * q
    dist = [0] * n
    stamp = [0] * n
    mark = 0
    heappush = heapq.heappush
    heappop = heapq.heappop

    for s, targets in by_start.items():
        mark += 1
        dist[s] = 0
        stamp[s] = mark
        if len(targets) == 1 and s in targets:
            # Every query from this start asks for the start itself: the
            # answer is 0 and no heap search is needed at all.
            for qi in targets[s]:
                answers[qi] = 0
            continue
        heap = [(0, s)]
        remaining = len(targets)
        while heap and remaining:
            d, u = heappop(heap)
            if stamp[u] != mark or d != dist[u]:
                continue  # stale heap entry: a shorter route already won
            slots = targets.get(u)
            if slots is not None:
                for qi in slots:
                    answers[qi] = d
                remaining -= 1
                if not remaining:
                    break
            for code in adj[u]:
                v = code & 32767
                nd = d + (code >> 15)
                if stamp[v] != mark or nd < dist[v]:
                    dist[v] = nd
                    stamp[v] = mark
                    heappush(heap, (nd, v))

    return answers


def read_case():
    """Return (input_bytes, output_path) for this run, or None for stdin."""
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if os.path.isdir(in_dir):
        names = sorted(
            name for name in os.listdir(in_dir) if name.endswith(".in")
        )
        if names:
            name = names[0]
            with open(os.path.join(in_dir, name), "rb") as fh:
                data = fh.read()
            stem = name[:-3]
            os.makedirs(out_dir, exist_ok=True)
            return data, os.path.join(out_dir, stem + ".out")
    return None, None


def main(argv):
    if len(argv) > 1 and argv[1] == "--self-test":
        return run_self_test()
    data, out_path = read_case()
    if data is None:
        data = sys.stdin.buffer.read()
    answers = solve_numbers(list(map(int, data.split())))
    text = "\n".join(map(str, answers)) + "\n"
    if out_path is None:
        sys.stdout.write(text)
    else:
        with open(out_path, "w") as fh:
            fh.write(text)
    return 0


def run_self_test():
    """Cross-check the solver against a plain reference on small cases."""
    import random

    def reference(n, edges, queries):
        adj = [[] for _ in range(n)]
        for u, v, w in edges:
            adj[u].append((v, w))
        out = []
        for s, t in queries:
            dist = {s: 0}
            heap = [(0, s)]
            while heap:
                d, u = heapq.heappop(heap)
                if d != dist.get(u):
                    continue
                if u == t:
                    break
                for v, w in adj[u]:
                    nd = d + w
                    if nd < dist.get(v, INF):
                        dist[v] = nd
                        heapq.heappush(heap, (nd, v))
            out.append(dist.get(t, -1))
        return out

    rng = random.Random(20261209)
    checks = 0
    for trial in range(300):
        n = rng.randrange(1, 13)
        m = rng.randrange(0, 30)
        edges = []
        for _ in range(m):
            edges.append(
                (rng.randrange(n), rng.randrange(n), rng.choice((0, 1, 2, 5, 10**12)))
            )
        q = rng.randrange(1, 20)
        queries = [(rng.randrange(n), rng.randrange(n)) for _ in range(q)]
        nums = [n, m, q]
        for u, v, w in edges:
            nums += [u, v, w]
        for s, t in queries:
            nums += [s, t]
        got = solve_numbers(nums)
        want = reference(n, edges, queries)
        assert got == want, (trial, got, want)
        checks += 1
    # Hand-built edges: self-loop with s == t, parallel edges, zero cycle,
    # unreachable, and a total past 2**53.
    cases = [
        ([1, 1, 1, 0, 0, 7, 0, 0], [0]),
        ([2, 3, 2, 0, 1, 9, 0, 1, 4, 0, 1, 4, 0, 1, 1, 0], [4, -1]),
        ([3, 3, 1, 0, 1, 0, 1, 2, 0, 2, 0, 0, 0, 2], [0]),
        ([2, 0, 2, 0, 0, 0, 1], [0, -1]),
        ([3, 2, 1, 0, 1, 2**53 + 1, 1, 2, 2**53 + 1, 0, 2],
         [2 * (2**53 + 1)]),
    ]
    for nums, want in cases:
        assert solve_numbers(nums) == want, (nums, solve_numbers(nums), want)
        checks += 1
    print(f"self-test: {checks} checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
