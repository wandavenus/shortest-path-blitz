# Design notes: where the time goes

The brief hides tests up to 25,000 nodes, 60,000 edges and 50,000
queries, but bounds the total reach over distinct sources to 160,000.
That bound is the whole game: work proportional to reach is fine,
work proportional to N times the number of sources is not, and work
proportional to Q times anything is fatal on the repeated-pairs test.

## Choices, in order of impact

1. Group queries by source first. The repeated-pairs case asks 50,000
   questions about 25 pairs from 6 sources; grouping turns it into 6
   searches. The many-sources case is the mirror image: 291 sources
   over small components, where per-source setup must stay tiny.
2. Stop each search when its last target settles. On the fan-out and
   grid cases the targets are spread out, but on chain-like cases the
   early exit still skips the tail of the component.
3. Pack edges and heap entries into single ints. A tuple edge costs an
   allocation at build time and an unpack per relaxation; a tuple heap
   entry compares element-wise. `(v << 40) | w` and
   `(distance << 15) | node` keep both on the fast int path, and the
   bit widths are safe because w <= 10^12 < 2^40 and N <= 25000 <
   2^15 by the stated bounds.
4. Reuse one distance list with a touched-node reset. Allocating
   `[INF] * N` per source is C-speed but scales with N * sources,
   which the many-sources test punishes; recording touched nodes
   scales with reach, which the rules bound.
5. Mark current targets in a bytearray. Set membership per heap pop
   also works, but a bytearray index is the cheapest settle test, and
   clearing marks is folded into the answer fill-in loop.
6. Parse with `map(int, data.split())`. It is not glamorous, but on
   180k integers it beats any hand-rolled Python scanner by a wide
   margin, and the input format (single spaces, no signs, no leading
   zeros) needs no validation.

## Correctness edges worth naming

- Zero-weight edges and zero cycles: Dijkstra only needs
  non-negative weights, and the stale-entry check `d != dist[u]`
  keeps zero cycles from looping.
- Parallel edges: all of them are stored; the lightest wins by
  relaxation, wherever it sits in the input.
- Self-loops never improve a distance and are relaxed harmlessly.
- `s == t` answers 0 without entering the search, even when a
  self-loop exists.
- Unreachable targets keep the default -1 because their distance
  stays INF; the fill-in loop only overwrites finite distances.
- Totals can pass 2^53, so nothing ever goes through float.

## Local check

All four public examples match the reference outputs byte for byte,
including the 13,003-node practice case with 10,000 queries from 3
sources, which runs in roughly 0.14 s of user time on this machine
including interpreter start.
