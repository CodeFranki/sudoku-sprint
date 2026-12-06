#!/usr/bin/env python3
"""Sudoku solver entry for the make.fun 64-Grid Sudoku Sprint.

Run once per test case by Python 3.13: reads the single batch file from
/input/<id>.in (first line = count, then one 81-char grid per line,
0 or . = blank) and writes the solved grids to /output/<id>.out.
Pure stdlib, deterministic. Incremental candidate masks + propagation
queue (naked singles) + dirty-unit hidden singles + MRV search on
copied state (81-int list copies, no clock, no randomness).
"""
import os
import sys

# --- static tables, built once at import ---
_PEERS = []
_UNITS = []
_UNITS_OF = [[] for _ in range(81)]
for _r in range(9):
    _UNITS.append(tuple(_r * 9 + _c for _c in range(9)))
for _c in range(9):
    _UNITS.append(tuple(_r * 9 + _c for _r in range(9)))
for _b in range(9):
    _br, _bc = (_b // 3) * 3, (_b % 3) * 3
    _UNITS.append(tuple((_br + _dr) * 9 + _bc + _dc for _dr in range(3) for _dc in range(3)))
for _i in range(81):
    _s = set()
    for _u in range(27):
        if _i in _UNITS[_u]:
            _UNITS_OF[_i].append(_u)
            _s.update(_UNITS[_u])
    _s.discard(_i)
    _PEERS.append(tuple(_s))
PEERS = tuple(_PEERS)
UNITS = tuple(_UNITS)
UNITS_OF = tuple(tuple(u) for u in _UNITS_OF)
del _PEERS, _UNITS, _UNITS_OF, _r, _c, _b, _br, _bc, _i, _s, _u

FULL = 0x1FF


def _propagate(grid, cand):
    """Propagate naked singles (queue) and hidden singles (dirty units only).
    Mutates grid/cand in place. Returns False on contradiction."""
    # initial queue: cells already singleton
    queue = [c for c in range(81) if grid[c] == 0 and cand[c] & (cand[c] - 1) == 0]
    dirty = [True] * 27
    while True:
        # --- naked singles ---
        while queue:
            cell = queue.pop()
            if grid[cell] or cand[cell] == 0:
                if grid[cell] == 0:
                    return False
                continue
            bit = cand[cell]
            grid[cell] = bit.bit_length()
            for p in PEERS[cell]:
                if grid[p] == 0 and cand[p] & bit:
                    cand[p] &= ~bit
                    if cand[p] == 0:
                        return False
                    if cand[p] & (cand[p] - 1) == 0:
                        queue.append(p)
            for u in UNITS_OF[cell]:
                dirty[u] = True
        # --- hidden singles, dirty units only ---
        found = False
        for u in range(27):
            if not dirty[u]:
                continue
            dirty[u] = False
            unit = UNITS[u]
            placed = 0
            for cell in unit:
                if grid[cell]:
                    placed |= 1 << (grid[cell] - 1)
            for d in range(9):
                bit = 1 << d
                if placed & bit:
                    continue
                last = -1
                n = 0
                for cell in unit:
                    if grid[cell] == 0 and cand[cell] & bit:
                        n += 1
                        last = cell
                        if n > 1:
                            break
                if n == 0:
                    return False
                if n == 1:
                    cand[last] = bit
                    queue.append(last)
                    found = True
        if not found:
            return True


def _search(grid, cand):
    if not _propagate(grid, cand):
        return None
    # MRV: empty cell with fewest candidates
    best = -1
    best_cand = 0
    best_n = 10
    for cell in range(81):
        if grid[cell] == 0:
            n = cand[cell].bit_count()
            if n == 0:
                return None
            if n < best_n:
                best_n = n
                best = cell
                best_cand = cand[cell]
                if n == 1:
                    break
    if best == -1:
        return ''.join(str(d) for d in grid)
    mask = best_cand
    while mask:
        bit = mask & -mask
        mask ^= bit
        g2 = grid[:]
        c2 = cand[:]
        c2[best] = bit
        r = _search(g2, c2)
        if r is not None:
            return r
    return None


def solve_one(s):
    grid = [0] * 81
    rows = [0] * 9
    cols = [0] * 9
    boxes = [0] * 9
    for i, ch in enumerate(s.strip()):
        if ch == '.' or ch == '0':
            continue
        d = ord(ch) - 48
        if d < 1 or d > 9:
            continue
        bit = 1 << (d - 1)
        r, c = i // 9, i % 9
        if (rows[r] | cols[c] | boxes[(r // 3) * 3 + c // 3]) & bit:
            return None
        grid[i] = d
        rows[r] |= bit
        cols[c] |= bit
        boxes[(r // 3) * 3 + c // 3] |= bit
    cand = [0] * 81
    for cell in range(81):
        if grid[cell] == 0:
            r, c = cell // 9, cell % 9
            used = rows[r] | cols[c] | boxes[(r // 3) * 3 + c // 3]
            cand[cell] = FULL & ~used
            if cand[cell] == 0:
                return None
    return _search(grid, cand)


def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    if len(sys.argv) > 1:  # local test: main.py <input-file> [output-file]
        in_path = sys.argv[1]
        out_path = sys.argv[2] if len(sys.argv) > 2 else None
    else:
        names = sorted(f for f in os.listdir(in_dir) if f.endswith('.in'))
        if not names:
            return
        in_path = os.path.join(in_dir, names[0])
        out_path = None
    case_id = os.path.splitext(os.path.basename(in_path))[0]
    if out_path is None:
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, case_id + '.out')
    with open(in_path, 'r') as f:
        data = f.read().split()
    if not data:
        return
    n = int(data[0])
    grids = data[1:1 + n]
    out = []
    for g in grids:
        sol = solve_one(g)
        out.append(sol if sol else g)
    with open(out_path, 'w') as f:
        f.write('\n'.join(out) + ('\n' if out else ''))


if __name__ == '__main__':
    main()
