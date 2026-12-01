# =============================================================================
# FILE   : backtracking.py
# OWNER  : Person B
# PURPOSE: Backtracking solver and input validator (MRV heuristic for speed).
# =============================================================================
#
# CONTRACT (board = 9x9 list of lists, 0 = empty):
#   is_valid_board(board)  -> True if no direct row/col/box conflicts
#   backtrack_solve(board) -> solved board (new list) or None if unsolvable
#   is_solvable(board)     -> True / False (used to validate user input)
#
# Extra helpers (used by the generator, the GUI and Person A's fallback):
#   candidates(board, r, c)           -> set of values that can legally go in a cell
#   is_valid_move(board, r, c, v)     -> True if v does not clash with its peers
#   find_conflicts(board)             -> set of (r, c) cells that are in conflict
#   count_solutions(board, limit=2)   -> number of solutions, stopped at `limit`
#
# NOTES / DECISIONS:
#   - The input board is NEVER modified; solvers work on a copy.
#   - MRV = always branch on the empty cell with the fewest candidates.
#     This keeps the search tree tiny and fails early on dead ends.
#   - backtrack_solve accepts optional `domains` (dict {(r, c): set of values}),
#     so Person A can run the fallback "guided by the reduced domains" after AC-3.
#   - `stats` (optional dict) counts nodes visited and backtracks for the report.
# =============================================================================

import copy

DIGITS = set(range(1, 10))


# ----------------------------------------------------------------------------
# Basic helpers
# ----------------------------------------------------------------------------
def box_start(r, c):
    """Top-left corner (row, col) of the 3x3 box that contains cell (r, c)."""
    return 3 * (r // 3), 3 * (c // 3)


def peers_values(board, r, c):
    """Set of non-zero values in the row, column and box of (r, c), excluding (r, c) itself."""
    vals = set()
    for k in range(9):
        if k != c and board[r][k]:
            vals.add(board[r][k])
        if k != r and board[k][c]:
            vals.add(board[k][c])
    br, bc = box_start(r, c)
    for i in range(br, br + 3):
        for j in range(bc, bc + 3):
            if (i, j) != (r, c) and board[i][j]:
                vals.add(board[i][j])
    return vals


def is_valid_move(board, r, c, v):
    """True if placing v at (r, c) does not clash with any peer."""
    return v not in peers_values(board, r, c)


def candidates(board, r, c):
    """Legal values for an empty cell (digits not used by its peers)."""
    return DIGITS - peers_values(board, r, c)

# what is board data structure ??
def _well_formed(board):
    """Shape and value-range check: 9 rows of 9 ints, each in 0..9."""
    if not isinstance(board, (list, tuple)) or len(board) != 9:
        return False
    for row in board:
        if not isinstance(row, (list, tuple)) or len(row) != 9:
            return False
        for v in row:
            if not isinstance(v, int) or isinstance(v, bool) or not 0 <= v <= 9:
                return False
    return True


# ----------------------------------------------------------------------------
# Validation of the input board (direct conflicts only, no search)
# ----------------------------------------------------------------------------
def find_conflicts(board):
    """Return the set of (r, c) cells whose value repeats in a row, column or box.
    Used by the GUI to highlight violating numbers."""
    bad = set()
    for r in range(9):
        for c in range(9):
            v = board[r][c]
            if v and v in peers_values(board, r, c):
                bad.add((r, c))
    return bad


def is_valid_board(board):
    """True if the board is well formed and has no direct row/column/box conflict.
    NOTE: a valid board is not necessarily solvable; use is_solvable for that."""
    return _well_formed(board) and not find_conflicts(board)


# ----------------------------------------------------------------------------
# Backtracking search with MRV
# ----------------------------------------------------------------------------
def _initial_domains(board, domains):
    """Build {(r, c): set} for every empty cell, intersecting with `domains` if given."""
    dom = {}
    for r in range(9):
        for c in range(9):
            if board[r][c] == 0:
                cand = candidates(board, r, c)
                if domains is not None and (r, c) in domains:
                    cand &= set(domains[(r, c)])
                dom[(r, c)] = cand
    return dom


def _search(board, dom, stats, limit, found):
    """Recursive MRV backtracking.

    `limit` = max number of solutions to look for (1 for solving, 2 for uniqueness).
    Solutions found are appended to `found` (as board copies). Returns True when
    the limit has been reached so the recursion can stop.
    """
    stats["nodes"] += 1

    # No empty cells left -> a complete solution.
    empty = [cell for cell in dom if board[cell[0]][cell[1]] == 0]
    if not empty:
        found.append(copy.deepcopy(board))
        return len(found) >= limit

    # MRV: pick the empty cell with the fewest *currently legal* candidates.
    best_cell, best_vals = None, None
    for (r, c) in empty:
        vals = dom[(r, c)] & candidates(board, r, c)
        if best_vals is None or len(vals) < len(best_vals):
            best_cell, best_vals = (r, c), vals
            if len(vals) == 0:        # dead end, fail immediately
                stats["backtracks"] += 1
                return False
            if len(vals) == 1:        # cannot do better than 1
                break

    r, c = best_cell
    for v in sorted(best_vals):
        board[r][c] = v
        if _search(board, dom, stats, limit, found):
            board[r][c] = 0
            return True
        board[r][c] = 0
    stats["backtracks"] += 1
    return False


def backtrack_solve(board, domains=None, stats=None):
    """Solve the board with backtracking + MRV.

    board   : 9x9 list of lists, 0 = empty (not modified).
    domains : optional {(r, c): set(values)} to restrict the search (AC-3 fallback).
    stats   : optional dict; filled with "nodes" and "backtracks".
    Returns a new solved board, or None if the board is invalid / unsolvable.
    """
    if not is_valid_board(board):
        return None
    st = stats if stats is not None else {}
    st["nodes"], st["backtracks"] = 0, 0
    work = copy.deepcopy([list(row) for row in board])
    dom = _initial_domains(work, domains)
    found = []
    _search(work, dom, st, 1, found)
    return found[0] if found else None


def count_solutions(board, limit=2):
    """Count solutions, stopping at `limit` (limit=2 is enough to test uniqueness)."""
    if not is_valid_board(board):
        return 0
    work = copy.deepcopy([list(row) for row in board])
    dom = _initial_domains(work, None)
    found = []
    _search(work, dom, {"nodes": 0, "backtracks": 0}, limit, found)
    return len(found)


def is_solvable(board):
    """True if the board is valid AND backtracking finds at least one solution."""
    return backtrack_solve(board) is not None
