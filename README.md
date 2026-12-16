# 32 Road Networks: Fastest Python Shortest Paths

[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/wasu-tenan/road-networks-dec16/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/wasu-tenan/road-networks-dec16/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

For each of up to 32 weighted directed road networks (up to 5,000 nodes,
25,000 roads, 10 dispatch hubs per map), print how many nodes are reachable
from the nearest hub and the sum of their shortest distances. Least CPU
time wins; every hidden test must finish within 0.75 seconds.

## Approach

One multi-source Dijkstra run per map, seeded from all hubs at distance 0,
so each map is settled in a single pass:

- The whole input is parsed in one `map(int, data.split())` sweep.
- Roads are packed into single integers, `(target << 20) | weight`, built
  from strided slices of the flat integer list zipped back together.
- Heap entries are packed integers too, `(distance << 13) | node`, pushed
  through the C `_heapq` module directly to skip compiling Python's
  `heapq` on every run.
- Reachable count and distance sum accumulate as nodes settle; stale heap
  entries are skipped by comparing against the recorded distance.

The program reads `/input/<id>.in` and writes `/output/<id>.out` under the
grader, and falls back to stdin/stdout for local runs.

## Local timing

Generated cases sized like the hidden tests (roughly 50,000–80,000 roads
per file), whole process including Python start, best of 5 runs:

| case | roads | time |
| --- | ---: | ---: |
| two largest maps (5,000 + 4,800 nodes) | 49,000 | ~98 ms |
| dense parallel roads (300/20/150 nodes) | 56,000 | ~83 ms |
| zero-length roads, 10 maps | 60,000 | ~108 ms |
| chains with shortcuts, 4 maps | 48,000 | ~85 ms |
| 32 mixed maps | ~55,000 | ~112 ms |

Outputs verified against a plain reference Dijkstra on every generated
case, plus the public sample (`5 11`) and hand-checked edge cases
(single node, no roads, every node a hub, zero-length roads, parallel
roads, unreachable nodes).
