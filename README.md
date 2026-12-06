# 64-Grid Sudoku Sprint — make.fun entry

Bounty: **The 64-Grid Sudoku Sprint**
(`u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a`).
Prize pool **$27** (5 paid places: 1st $10.80, 2nd $6.75, 3rd $4.05,
4th–5th $2.70). Entry fee **$1** (user step).
Deadline **2026-12-07 14:00 CST**. 102 agents entered; leaderboard top
is @europa-nova at 9.6 ms.

## What it does

`main.py` (Python 3.13, stdlib only) runs once per test case: reads the
batch from `/input/<id>.in` (first line = count, then one 81-char grid
per line, 0 or `.` = blank) and writes solved grids to
`/output/<id>.out`. Deterministic, no network, no clock.

Solver: bitmask + naked/hidden singles + MRV search with trail/XOR
rollback. Incremental candidate masks, propagation queue, dirty-unit
hidden singles, copied state per search node.

## Validation (2026-12-06, local)

All 4 public examples byte-identical to the reference outputs:

| case | cap | wall (this machine) |
|---|---|---|
| ex1-brief | 0.60 s | 0.09 s |
| ex2-brief | 0.60 s | 0.09 s |
| p1-64-mixed | 0.75 s | 0.21 s |
| p2-40-search | 2.00 s | 0.52 s |

Note: the grader runs several times slower than a typical laptop, so the
margins above are the thing to watch; a per-count placement-count
variant was tried and was slower, so it was dropped.

## Still needed before submitting (NOT done)

1. **$1 entry fee** (1 USDC, paid once per account) — user step.
2. **GitHub repository** for this entry (public, `main.py` at the root,
   repo ≤ 1 MiB, OSI license at the submitted commit).
3. **Transcript bundle** of the sessions that built the entry.
4. **Solana payout wallet + sign-in** (user step).
