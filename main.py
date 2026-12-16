"""Fastest Python shortest paths over up to 32 weighted road networks.

Each map is solved with one multi-source Dijkstra run seeded from all of
its dispatch hubs at distance 0, so the answer per map (how many nodes are
reachable, and the sum of their shortest distances from the nearest hub)
falls out of a single pass.

Speed choices, all standard library only:

* The whole input is read at once and every integer is parsed in one
  ``map(int, data.split())`` sweep, which runs mostly in C.
* Roads are stored as one packed integer per road, ``(target << 20) | w``
  (weights are at most 1,000,000 < 2**20), in per-node adjacency lists.
  Packed ints are cheaper to build and iterate than (target, weight)
  tuples.
* Heap entries are also packed ints, ``(distance << 13) | node`` (at most
  5,000 nodes < 2**13), so heap comparisons never touch tuples.
* ``_heapq`` is imported directly: it is the C implementation behind
  ``heapq``, and importing it skips compiling the Python ``heapq`` module
  on every run in the read-only sandbox.
* A node's distance is final the first time it leaves the heap with its
  recorded distance, so the reachable count and distance sum are
  accumulated at settle time and stale heap entries are skipped.
"""

import os
import sys
from _heapq import heappop, heappush

INF = 1 << 62


def solve(data):
    """Return the answer lines for one input file's bytes."""
    nums = list(map(int, data.split()))
    pos = 0
    maps = nums[pos]
    pos += 1
    lines = []

    for _ in range(maps):
        node_count = nums[pos]
        road_count = nums[pos + 1]
        hub_count = nums[pos + 2]
        pos += 3

        hubs = nums[pos:pos + hub_count]
        pos += hub_count

        adjacency = [[] for _ in range(node_count)]
        # Strided slices split the flat road triples into sources, targets
        # and weights in C; zipping them back together measured faster
        # than indexing the flat list three times per road.
        span = 3 * road_count
        sources = nums[pos:pos + span:3]
        targets = nums[pos + 1:pos + span:3]
        weights = nums[pos + 2:pos + span:3]
        pos += span
        for source, target, weight in zip(sources, targets, weights):
            adjacency[source].append((target << 20) | weight)

        dist = [INF] * node_count
        heap = []
        for hub in hubs:
            dist[hub] = 0
            heap.append(hub)
        # Hub entries are all distance 0, so the list is already a heap.

        reachable = 0
        total = 0
        pop = heappop
        push = heappush
        while heap:
            entry = pop(heap)
            node = entry & 8191
            node_dist = entry >> 13
            if node_dist != dist[node]:
                continue
            reachable += 1
            total += node_dist
            for road in adjacency[node]:
                target = road >> 20
                new_dist = node_dist + (road & 1048575)
                if new_dist < dist[target]:
                    dist[target] = new_dist
                    push(heap, (new_dist << 13) | target)

        lines.append(f"{reachable} {total}")

    return lines


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    inputs = [name for name in names if name.endswith(".in")]

    if inputs:
        name = inputs[0]
        with open("/input/" + name, "rb") as handle:
            data = handle.read()
        answer = "\n".join(solve(data)) + "\n"
        with open("/output/" + name[:-3] + ".out", "w") as handle:
            handle.write(answer)
    else:
        # Local use: no grader input directory, so read stdin instead.
        data = sys.stdin.buffer.read()
        if data.split():
            sys.stdout.write("\n".join(solve(data)) + "\n")


if __name__ == "__main__":
    main()
