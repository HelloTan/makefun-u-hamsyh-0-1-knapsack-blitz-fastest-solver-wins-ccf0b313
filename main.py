#!/usr/bin/env python3
"""0/1 Knapsack Blitz -- exact solver, fastest-solver-wins.

Reads one batch of knapsack cases from /input/<id>.in and writes one
answer line per case to /output/<id>.out.  The competition runs the
program as `python3 -P -s main.py` with stdin closed and stdout ignored,
so the program reads a file and writes a file instead.  For local runs,
pass the input and output paths as argv[1] and argv[2]; with no paths
it falls back to stdin/stdout.

Method per case (every method exact, no heuristics):
  * Drop items heavier than W and items of value 0: neither can ever
    raise the maximum.  A weight-0 item of positive value is always
    taken and counted up front.
  * If every usable item fits, the answer is their total value.
  * Otherwise pick the cheapest exact method for the case:
      - DP over capacities when n * W is small,
      - DP over values (min weight per value) when n * total-value
        is small,
      - meet-in-the-middle when n <= 30 and both DPs are large.
  Both DPs run their inner loop with C-speed map() calls, so a
  million cells cost tens of milliseconds instead of a second of
  Python-level looping.
"""

import os
import sys
from bisect import bisect_right
from itertools import repeat
from operator import add

_INF = 1 << 62


def _dp_capacity(items, cap):
    """Max value with capacity cap; items are (weight, value) pairs."""
    dp = [0] * (cap + 1)
    for w, v in items:
        lim = cap + 1 - w
        dp[w:] = list(map(max, dp[w:], map(add, dp[:lim], repeat(v))))
    return dp[cap]


def _dp_value(items, cap, total_value):
    """Max value with capacity cap, via a min-weight-per-value DP."""
    dp = [_INF] * (total_value + 1)
    dp[0] = 0
    for w, v in items:
        lim = total_value + 1 - v
        dp[v:] = list(map(min, dp[v:], map(add, dp[:lim], repeat(w))))
    for value in range(total_value, -1, -1):
        if dp[value] <= cap:
            return value
    return 0


def _meet_in_the_middle(items, cap):
    """Exact meet-in-the-middle for n <= 30 with huge W and values."""
    half = len(items) // 2
    first = [(0, 0)]
    for w, v in items[:half]:
        first += [(a + w, b + v) for a, b in first if a + w <= cap]
    second = [(0, 0)]
    for w, v in items[half:]:
        second += [(a + w, b + v) for a, b in second if a + w <= cap]
    second.sort()
    weights = []
    best_values = []
    best = -1
    for w, v in second:
        if v > best:
            best = v
            weights.append(w)
            best_values.append(v)
    answer = 0
    for w, v in first:
        i = bisect_right(weights, cap - w) - 1
        if i >= 0:
            total = v + best_values[i]
            if total > answer:
                answer = total
    return answer


def _solve_case(items, cap, total_weight, total_value):
    """items: usable (weight, value) pairs, weight >= 1, value > 0."""
    if not items:
        return 0
    if total_weight <= cap:
        return total_value
    if cap == 0:
        return 0
    n = len(items)
    if n == 1:
        return items[0][1]
    if n == 2:
        (w0, v0), (w1, v1) = items
        best = v0 if v0 > v1 else v1
        if w0 + w1 <= cap and v0 + v1 > best:
            best = v0 + v1
        return best
    cap_cells = n * cap
    val_cells = n * total_value
    cheaper = cap_cells if cap_cells < val_cells else val_cells
    if n <= 30 and cheaper > 600000:
        return _meet_in_the_middle(items, cap)
    if cap_cells <= val_cells:
        return _dp_capacity(items, cap)
    return _dp_value(items, cap, total_value)


def solve_all(data):
    """Solve every case in one input batch; data is the raw input bytes."""
    nums = list(map(int, data.split()))
    if not nums:
        return []
    it = iter(nums)
    t = next(it)
    answers = []
    for _ in range(t):
        n = next(it)
        cap = next(it)
        if cap < 0:
            raise ValueError("capacity must not be negative, got %d" % cap)
        base = 0
        items = []
        total_weight = 0
        total_value = 0
        for _ in range(n):
            w = next(it)
            v = next(it)
            if w < 0:
                raise ValueError("item weight must not be negative, got %d" % w)
            if v < 0:
                raise ValueError("item value must not be negative, got %d" % v)
            if v <= 0 or w > cap:
                continue
            if w == 0:
                base += v
                continue
            items.append((w, v))
            total_weight += w
            total_value += v
        answers.append(base + _solve_case(items, cap, total_weight, total_value))
    return answers


def main(argv):
    in_path = None
    out_path = None
    if len(argv) >= 3:
        in_path, out_path = argv[1], argv[2]
    else:
        try:
            names = sorted(os.listdir("/input"))
        except OSError:
            names = []
        picked = None
        for name in names:
            if name.endswith(".in"):
                picked = name
                break
        if picked is not None:
            in_path = os.path.join("/input", picked)
            os.makedirs("/output", exist_ok=True)
            out_path = os.path.join("/output", picked[:-3] + ".out")
    if in_path is None:
        data = sys.stdin.buffer.read()
        answers = solve_all(data)
        sys.stdout.buffer.write(("".join(str(a) + "\n" for a in answers)).encode())
        return
    with open(in_path, "rb") as fh:
        data = fh.read()
    answers = solve_all(data)
    with open(out_path, "wb") as fh:
        fh.write(("".join(str(a) + "\n" for a in answers)).encode())


if __name__ == "__main__":
    main(sys.argv)
