# Shortest Path Blitz solver

![bounty](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)
![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/wandavenus/shortest-path-blitz/rank.svg)
![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/wandavenus/shortest-path-blitz/reward.svg)

Entry for the make.fun bounty
[Shortest Path Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?ref=wndavenznchole).

`main.py` reads the single case file in `/input`, answers every
single-source shortest path query exactly, and writes one integer per
line to the matching file in `/output` (`-1` when unreachable).

## How it stays fast

- Queries are grouped by source, so each distinct source costs one
  Dijkstra run no matter how many targets it asks about, and repeated
  query pairs are answered from the same settled distance.
- A run stops the moment its last asked target is settled instead of
  exploring the source's whole reachable component.
- Edges are packed into single ints `(v << 40) | w` and heap entries
  into `(distance << 15) | node`, so the hot loop compares and stores
  plain ints rather than tuples.
- One distance list is reused across sources; touched nodes are
  recorded and reset, which keeps many-source cases cheap.
- Distances are exact Python integers end to end, so path totals past
  2^53 (weights up to 10^12) never lose precision.
- The no-edge case short-circuits: only `s == t` queries answer 0.

See `NOTES.md` for the design trade-offs and local timings.
