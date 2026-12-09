[![Make.fun Competition](https://make.fun/api/badges/competition/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/competitions/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Make.fun Entry](https://make.fun/api/badges/entry/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/edisonradit93/makefun-knapsack-blitz-20261209.svg)](https://make.fun/competitions/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Make.fun Rank](https://make.fun/api/badges/rank/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/edisonradit93/makefun-knapsack-blitz-20261209.svg)](https://make.fun/competitions/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

# 0/1 Knapsack Blitz — Exact Solver

Fastest-CPU exact 0/1 Knapsack solver in Python 3.13 (standard library only) for Make.fun competition `u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313`.

## Approach

- **Fast Batch I/O**: Single binary read (`rb`) + `map(int, data.split())` and single ASCII output write.
- **Item Filtering & Regime 4**: Filters out items with `w > W` or `v == 0`; if total usable weight `<= W`, returns total usable value immediately.
- **Branch & Bound (`solve_bnb`)**: `bisect_right`-accelerated fractional LP upper bound over `v/w`-sorted prefix sums with greedy lower bound and bounded node budget.
- **Regime 3 (`solve_mitm`)**: Meet-in-the-Middle with iterative sorted merge, per-step Pareto dominance pruning, and linear two-pointer scan.
- **Regime 1 (`solve_capacity_dp`)**: Capacity DP with weight-bucket deduplication (`W // w` cap when `n > W`), ascending-weight `cur_max` bound, and C-iterator `map(add, ...)` + list comprehension.
- **Regime 2 (`solve_value_dp`)**: Value DP with `cur_max` bound and C-iterator `map(add, ...)` + list comprehension.
