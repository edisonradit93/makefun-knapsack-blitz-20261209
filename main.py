from bisect import bisect_right
from itertools import repeat
from operator import add
import os
import sys


def solve_bnb(ws: list[int], vs: list[int], n: int, W: int, node_limit: int) -> int | None:
    order = sorted(range(n), key=lambda i: vs[i] / ws[i], reverse=True)
    sw = [ws[i] for i in order]
    sv = [vs[i] for i in order]

    # Greedy lower bound
    best = 0
    cw = 0
    for w, v in zip(sw, sv):
        if cw + w <= W:
            cw += w
            best += v

    pref_w = [0] * (n + 1)
    pref_v = [0] * (n + 1)
    pw = 0
    pv = 0
    for i in range(n):
        pw += sw[i]
        pv += sv[i]
        pref_w[i + 1] = pw
        pref_v[i + 1] = pv

    # Quick check at root
    target = W
    k = bisect_right(pref_w, target, 0, n + 1) - 1
    root_ub = pref_v[k] + (sv[k] * (target - pref_w[k])) // sw[k] if k < n else pref_v[n]
    if root_ub <= best:
        return best

    stack = [(0, 0, 0, root_ub)]
    nodes = 0
    pop = stack.pop
    push = stack.append

    while stack:
        nodes += 1
        if nodes > node_limit:
            return None
        idx, cw, cv, ub_val = pop()
        if ub_val <= best:
            continue
        if idx == n:
            if cv > best:
                best = cv
            continue

        rem = W - cw
        pwi = pref_w[idx]
        pvi = pref_v[idx]
        if pw - pwi <= rem:
            tot = cv + (pv - pvi)
            if tot > best:
                best = tot
            continue

        w = sw[idx]
        v = sv[idx]

        # Branch: exclude idx
        nxt = idx + 1
        pwn = pwi + w
        pvn = pvi + v
        target_ex = pwn + rem
        k_ex = bisect_right(pref_w, target_ex, nxt, n + 1) - 1
        if k_ex < n:
            ub_ex = cv + (pref_v[k_ex] - pvn) + (sv[k_ex] * (target_ex - pref_w[k_ex])) // sw[k_ex]
        else:
            ub_ex = cv + (pv - pvn)
        if ub_ex > best:
            push((nxt, cw, cv, ub_ex))

        # Branch: include idx
        if w <= rem:
            ncv = cv + v
            if ncv > best:
                best = ncv
            # Upper bound for include is the same as parent ub_val if idx was taken fractionally/wholly,
            # or tighter, so we can reuse ub_val (if nxt == n, check handled above).
            if ub_val > best:
                push((nxt, cw + w, ncv, ub_val))

    return best


def solve_capacity_dp(ws: list[int], vs: list[int], n: int, W: int) -> int:
    if n > W:
        buckets: dict[int, list[int]] = {}
        for w, v in zip(ws, vs):
            if w in buckets:
                buckets[w].append(v)
            else:
                buckets[w] = [v]
        new_ws: list[int] = []
        new_vs: list[int] = []
        for w, vals in buckets.items():
            cap_cnt = W // w
            if len(vals) > cap_cnt:
                vals.sort(reverse=True)
                vals = vals[:cap_cnt]
            for v in vals:
                new_ws.append(w)
                new_vs.append(v)
        ws = new_ws
        vs = new_vs
        n = len(ws)
        if sum(ws) <= W:
            return sum(vs)

    order = sorted(range(n), key=ws.__getitem__)
    dp = [0] * (W + 1)
    cur_max = 0
    best_full = 0
    for idx in order:
        w = ws[idx]
        v = vs[idx]
        if w == W:
            if v > best_full:
                best_full = v
            continue
        prev_max = cur_max
        cur_max += w
        if cur_max > W:
            cur_max = W
        if cur_max > prev_max:
            dp[prev_max + 1 : cur_max + 1] = repeat(dp[prev_max], cur_max - prev_max)
        end = cur_max + 1
        dp[w:end] = [a if a >= b else b for a, b in zip(dp[w:end], map(add, dp[: end - w], repeat(v)))]

    ans = dp[cur_max]
    return ans if ans >= best_full else best_full


def solve_value_dp(ws: list[int], vs: list[int], n: int, W: int, sum_v: int) -> int:
    inf = W + 1
    dp = [0] + [inf] * sum_v
    cur_max = 0
    for w, v in zip(ws, vs):
        cur_max += v
        end = cur_max + 1
        dp[v:end] = [a if a <= b else b for a, b in zip(dp[v:end], map(add, dp[: end - v], repeat(w)))]

    for val in range(sum_v, -1, -1):
        if dp[val] <= W:
            return val
    return 0


def gen_pareto(items: list[tuple[int, int]], W: int) -> list[tuple[int, int]]:
    states = [(0, 0)]
    for wi, vi in items:
        shifted = [(w + wi, v + vi) for w, v in states if w + wi <= W]
        if not shifted:
            continue
        merged: list[tuple[int, int]] = []
        i = 0
        j = 0
        la = len(states)
        lb = len(shifted)
        max_v = -1
        append = merged.append
        while i < la and j < lb:
            aw, av = states[i]
            bw, bv = shifted[j]
            if aw < bw:
                if av > max_v:
                    append((aw, av))
                    max_v = av
                i += 1
            elif bw < aw:
                if bv > max_v:
                    append((bw, bv))
                    max_v = bv
                j += 1
            else:
                if av >= bv:
                    if av > max_v:
                        append((aw, av))
                        max_v = av
                else:
                    if bv > max_v:
                        append((bw, bv))
                        max_v = bv
                i += 1
                j += 1
        while i < la:
            aw, av = states[i]
            if av > max_v:
                append((aw, av))
                max_v = av
            i += 1
        while j < lb:
            bw, bv = shifted[j]
            if bv > max_v:
                append((bw, bv))
                max_v = bv
            j += 1
        states = merged
    return states


def solve_mitm(ws: list[int], vs: list[int], n: int, W: int) -> int:
    mid = n >> 1
    items = list(zip(ws, vs))
    left = gen_pareto(items[:mid], W)
    right = gen_pareto(items[mid:], W)
    j = len(right) - 1
    best = 0
    for lw, lv in left:
        rem = W - lw
        while right[j][0] > rem:
            j -= 1
        val = lv + right[j][1]
        if val > best:
            best = val
    return best


def solve_file(in_path: str, out_path: str) -> None:
    with open(in_path, "rb") as f:
        data = list(map(int, f.read().split()))

    t = data[0]
    pos = 1
    out = [None] * t

    for case_idx in range(t):
        n_raw = data[pos]
        W = data[pos + 1]
        pos += 2

        if n_raw == 0 or W == 0:
            pos += 2 * n_raw
            out[case_idx] = "0"
            continue

        end_pos = pos + 2 * n_raw
        ws: list[int] = []
        vs: list[int] = []
        sum_w = 0
        sum_v = 0
        for w, v in zip(data[pos:end_pos:2], data[pos + 1 : end_pos : 2]):
            if w <= W and v > 0:
                ws.append(w)
                vs.append(v)
                sum_w += w
                sum_v += v
        pos = end_pos

        n = len(ws)
        if n == 0:
            ans = 0
        elif sum_w <= W:
            ans = sum_v
        elif n == 1:
            ans = vs[0]
        elif n == 2:
            ans = vs[0] + vs[1] if ws[0] + ws[1] <= W else (vs[0] if vs[0] >= vs[1] else vs[1])
        else:
            cost_mitm = 1 << ((n + 1) >> 1)
            cost_w = n * W
            cost_v = n * sum_v
            use_mitm = n <= 30 and cost_mitm <= cost_w and cost_mitm <= cost_v

            ans = None
            if n >= 10:
                limit = 3000 if use_mitm else 15000
                ans = solve_bnb(ws, vs, n, W, limit)

            if ans is None:
                if use_mitm:
                    ans = solve_mitm(ws, vs, n, W)
                elif cost_w <= cost_v:
                    ans = solve_capacity_dp(ws, vs, n, W)
                else:
                    ans = solve_value_dp(ws, vs, n, W, sum_v)

        out[case_idx] = str(ans)

    with open(out_path, "wb") as f:
        f.write(("\n".join(out) + "\n").encode("ascii"))


def main() -> None:
    if len(sys.argv) >= 3:
        solve_file(sys.argv[1], sys.argv[2])
        return

    in_dir = "/input"
    out_dir = "/output"
    in_name = None
    with os.scandir(in_dir) as it:
        for entry in it:
            if entry.name.endswith(".in"):
                in_name = entry.name
                break
            in_name = entry.name
    if in_name is None:
        return
    stem = in_name[:-3] if in_name.endswith(".in") else in_name
    solve_file(os.path.join(in_dir, in_name), os.path.join(out_dir, stem + ".out"))


if __name__ == "__main__":
    main()
