"""Shortest Path Blitz solver.

One Dijkstra run per distinct query source, stopping as soon as every
target asked from that source is settled.  Two packings keep the inner
loop on plain ints, which CPython compares and stores faster than
tuples:

* an edge u -> v with weight w is stored in adj[u] as (v << 40) | w
  (weights fit in 40 bits: w <= 10**12 < 2**40);
* a heap entry is (distance << 15) | node  (node ids fit in 15 bits:
  N <= 25000 < 2**15), so heapq never builds or compares tuples.

Distances live in one list reused across sources; nodes touched by a
run are recorded and reset to INF afterwards, so a case with hundreds
of sources never pays for a fresh [INF] * N each time.  Targets of the
current source are marked in a bytearray for O(1) settle checks.
Answers are exact Python ints, so totals past 2**53 stay exact.
"""

import os
import sys
from heapq import heappop, heappush

INF = 1 << 62
WMASK = (1 << 40) - 1
NMASK = (1 << 15) - 1


def solve(data):
    nums = list(map(int, data.split()))
    n, m, q = nums[0], nums[1], nums[2]

    if m == 0:
        # No edges: only s == t queries answer 0, the rest are -1.
        answers = [-1] * q
        it = iter(nums[3:3 + 2 * q])
        idx = 0
        for s, t in zip(it, it):
            if s == t:
                answers[idx] = 0
            idx += 1
        return answers

    adj = [[] for _ in range(n)]
    edge_nums = nums[3:3 + 3 * m]
    it = iter(edge_nums)
    for u, v, w in zip(it, it, it):
        adj[u].append((v << 40) | w)

    answers = [-1] * q
    by_source = {}
    query_nums = nums[3 + 3 * m:3 + 3 * m + 2 * q]
    it = iter(query_nums)
    idx = 0
    for s, t in zip(it, it):
        if s == t:
            answers[idx] = 0
        else:
            targets = by_source.get(s)
            if targets is None:
                by_source[s] = {t: [idx]}
            else:
                slot = targets.get(t)
                if slot is None:
                    targets[t] = [idx]
                else:
                    slot.append(idx)
        idx += 1

    if not by_source:
        return answers

    dist = [INF] * n
    mark = bytearray(n)
    for s, targets in by_source.items():
        remaining = len(targets)
        for t in targets:
            mark[t] = 1
        touched = [s]
        dist[s] = 0
        heap = [s]
        push = heappush
        pop = heappop
        while heap:
            entry = pop(heap)
            u = entry & NMASK
            d = entry >> 15
            if d != dist[u]:
                continue
            if mark[u]:
                mark[u] = 0
                remaining -= 1
                if not remaining:
                    break
            for e in adj[u]:
                v = e >> 40
                nd = d + (e & WMASK)
                if nd < dist[v]:
                    if dist[v] == INF:
                        touched.append(v)
                    dist[v] = nd
                    push(heap, (nd << 15) | v)
        for t, slots in targets.items():
            value = dist[t]
            if value != INF:
                for slot in slots:
                    answers[slot] = value
            mark[t] = 0
        for node in touched:
            dist[node] = INF
    return answers


def main():
    if len(sys.argv) > 2:
        in_path, out_path = sys.argv[1], sys.argv[2]
    else:
        name = os.listdir("/input")[0]
        in_path = "/input/" + name
        out_path = "/output/" + name.rsplit(".", 1)[0] + ".out"
    with open(in_path, "rb") as fh:
        data = fh.read()
    answers = solve(data)
    with open(out_path, "wb") as fh:
        fh.write(("\n".join(map(str, answers)) + "\n").encode())


if __name__ == "__main__":
    main()
