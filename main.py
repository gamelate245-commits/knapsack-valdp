# 0/1 Knapsack Blitz — value-DP variant (v2)
# Python 3.13, standard library only.
# Reads the batch from /input/<id>.in, writes answers to /output/<id>.out.
# Primary method: DP over total value (min weight to achieve each value),
# with items sorted by value ascending and the inner loop bounded to the
# reachable value range, so total work is ~sum of running value sums
# instead of n * total_value.
# Fallbacks: capacity DP when total value is huge, meet-in-the-middle for
# n <= 30, and the all-fit shortcut. Every case is answered exactly.

import os
import sys
from bisect import bisect_right

INF = 10 ** 19


def value_dp(items, W):
    # items: list of (weight, value), value > 0, weight <= W.
    # dp[v] = minimum weight achieving total value v.
    # Speed revision: items sorted by value ascending, so the reachable
    # value range (cur) grows slowly and the inner loop only scans values
    # that are actually reachable so far; local bindings keep the hot loop
    # tight. Total inner iterations are ~sum of the running value sums
    # instead of n * total_value.
    total_v = 0
    for _, v in items:
        total_v += v
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    cur = 0
    for w, v in items:
        hi = cur + v
        d = dp
        for val in range(hi, v - 1, -1):
            cand = d[val - v] + w
            if cand < d[val]:
                d[val] = cand
        cur = hi
    for val in range(total_v, -1, -1):
        if dp[val] <= W:
            return val
    return 0


NEG = -(10 ** 18)


def capacity_dp(items, W):
    # dp[c] = maximum value achievable with total weight EXACTLY c
    # (NEG = unreachable). Exact-weight semantics are what make the
    # reachable-range bound below sound: dp[c] for c beyond the total
    # weight of the items processed so far is NEG, never a stale 0 that
    # the recurrence could mistake for a real subset. (A plain 0-filled
    # "weight at most c" table is NOT safe to truncate this way: entries
    # past the reachable range read as 0 and the final answer comes out
    # too low. Found by the p1-practice reference check, cases 9 and 17.)
    # Answer = max over c of dp[c]; total value is at most
    # 20000 * 10^9 = 2*10^13, far below |NEG|, so NEG + v can never
    # outrank a real answer.
    dp = [NEG] * (W + 1)
    dp[0] = 0
    cur = 0
    for w, v in items:
        hi = cur + w
        if hi > W:
            hi = W
        d = dp
        for c in range(hi, w - 1, -1):
            cand = d[c - w] + v
            if cand > d[c]:
                d[c] = cand
        cur = hi
    return max(dp)


def mitm(items, W):
    # Meet in the middle, n <= 30.
    n = len(items)
    half = n // 2
    left = items[:half]
    right = items[half:]

    def subsets(part):
        out = [(0, 0)]
        for w, v in part:
            out += [(sw + w, sv + v) for sw, sv in out]
        return out

    r = subsets(right)
    r.sort()
    # Pareto filter: keep increasing weights with strictly increasing values.
    rw = []
    rv = []
    best = -1
    for w, v in r:
        if v > best:
            best = v
            rw.append(w)
            rv.append(v)
    best_ans = 0
    for w, v in subsets(left):
        if w > W:
            continue
        i = bisect_right(rw, W - w) - 1
        if i >= 0:
            ans = v + rv[i]
            if ans > best_ans:
                best_ans = ans
    return best_ans


def solve_case(items, W):
    # Keep only usable items with positive value.
    usable = [(w, v) for w, v in items if w <= W and v > 0]
    if not usable:
        return 0
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    n = len(usable)
    if n * total_v <= 2000000:
        # Value DP is the primary method: sort by value ascending so the
        # reachable-range bound in value_dp stays small for as long as
        # possible (small-value items first).
        usable.sort(key=lambda it: it[1])
        return value_dp(usable, W)
    if n * W <= 2000000:
        return capacity_dp(usable, W)
    if n <= 30:
        return mitm(usable, W)
    # Rules guarantee one of the bounds above; fall back to value DP anyway.
    return value_dp(usable, W)


def main():
    in_dir = "/input"
    out_dir = "/output"
    names = os.listdir(in_dir)
    name = names[0]
    with open(os.path.join(in_dir, name), "r") as f:
        data = list(map(int, f.read().split()))
    pos = 0
    t = data[pos]
    pos += 1
    answers = []
    for _ in range(t):
        n, W = data[pos], data[pos + 1]
        pos += 2
        items = []
        for _ in range(n):
            items.append((data[pos], data[pos + 1]))
            pos += 2
        answers.append(str(solve_case(items, W)))
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
