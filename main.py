# SPDX-License-Identifier: MIT
"""Minimum spanning tree solver (Kruskal) for make.fun's MST Blitz bounty.

Reads the graph from /input/<id>.in and writes the exact MST total weight
(or -1 when disconnected) to /output/<id>.out. Python 3.13 stdlib only.

Speed notes (score is CPU time, caps ~1.05-1.28 s per hidden test incl.
interpreter start):
- Whole-file byte read + one C-level split + map(int, ...) parse.
- Edges built as (weight, u, v) tuples in a list comprehension and sorted
  by the C sort (weight first, so exact big-int ordering, never float).
- Iterative union-find with path halving and union by size; no recursion.
- Loops are dropped while building the edge list; the scan stops as soon
  as n-1 tree edges are taken. No per-edge function calls in the hot loop.
"""

import os

# The grader mounts the case under these paths: in its docker sandbox they
# are /input and /output; under the local process driver they are temp dirs
# named by MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR (same convention as the
# house null entry). Default to the sandbox paths.
_INPUT_DIR = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
_OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def main():
    names = os.listdir(_INPUT_DIR)
    in_name = names[0]
    with open(_INPUT_DIR + "/" + in_name, "rb") as f:
        data = f.read()

    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]

    if n == 1:
        ans = 0
    elif m < n - 1:
        # Fewer edges than a spanning tree needs: cannot be connected.
        ans = -1
    else:
        # (weight, u, v) triples; loops can never join the tree.
        edges = [
            (nums[i + 2], nums[i], nums[i + 1])
            for i in range(2, 2 + 3 * m, 3)
            if nums[i] != nums[i + 1]
        ]
        edges.sort()

        parent = list(range(n))
        size = [1] * n
        total = 0
        taken = 0
        need = n - 1

        for w, u, v in edges:
            # Find u with path halving.
            pu = u
            p = parent[pu]
            while p != pu:
                parent[pu] = parent[p]
                pu = p
                p = parent[pu]
            # Find v with path halving.
            pv = v
            p = parent[pv]
            while p != pv:
                parent[pv] = parent[p]
                pv = p
                p = parent[pv]
            if pu != pv:
                if size[pu] < size[pv]:
                    pu, pv = pv, pu
                parent[pv] = pu
                size[pu] += size[pv]
                total += w
                taken += 1
                if taken == need:
                    break

        ans = total if taken == need else -1

    out_name = in_name[:-3] + ".out" if in_name.endswith(".in") else in_name + ".out"
    with open(_OUTPUT_DIR + "/" + out_name, "w") as f:
        f.write(str(ans))
        f.write("\n")


if __name__ == "__main__":
    main()
