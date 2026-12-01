# =============================================================================
# FILE   : generator.py
# OWNER  : Person B
# PURPOSE: Random puzzle generator + difficulty score (always solvable, unique).
# =============================================================================
#
# CONTRACT:
#   generate_puzzle(difficulty, seed=None) -> 9x9 board, 0 = empty
#       difficulty in {"easy", "intermediate", "hard"}
#   generate_full_grid(seed=None)          -> complete random valid grid
#   difficulty_score(board)                -> float in [1, 9]
#   classify(board)                        -> "easy" | "intermediate" | "hard"
#   count_empty(board)                     -> number of empty cells
#
# DIFFICULTY SCORE (team definition):
#   score = average domain size over the EMPTY cells, where a cell's domain is
#   the set of digits not used by its row / column / box (initial domains,
#   before AC-3). A cell with 1 candidate is trivial, a cell with 9 is wide open.
#   So the score always lies in [1, 9]: low = easy, high = hard.
#
# BANDS:
#   The interval [1, 9] is split in three parts. Two versions are kept here,
#   switch with USE_THEORETICAL_BANDS:
#
#   THEORETICAL (equal thirds [1,3] [4,6] [7,9], i.e. thresholds 4 and 7):
#       easy < 4 <= intermediate < 7 <= hard
#     PROBLEM (measured): a puzzle with a UNIQUE solution never gets a score
#     above ~4.2, because it needs enough clues (>= 17). So "hard" (>= 7) can
#     never be generated and "intermediate" is barely reachable.
#
#   PRACTICAL (default, same idea but calibrated on the measured range 1..~4.2):
#       easy < 2.5 <= intermediate < 3.3 <= hard
#
# HOW GENERATION WORKS:
#   1. Fill a complete grid with randomized backtracking.
#   2. Visit cells in random order and try to blank each one. Keep a removal only
#      if (a) the solution stays unique and (b) the score does not pass the top
#      of the target band.
#   3. Stop when the score reaches the goal for that difficulty; retry with a
#      new random grid if the final score is outside the band.
# =============================================================================

import copy
import random

from backtracking import candidates, count_solutions

USE_THEORETICAL_BANDS = False

# difficulty -> (low, high) : accepted score is  low <= score < high
THEORETICAL_BANDS = {"easy": (1.0, 4.0), "intermediate": (4.0, 7.0), "hard": (7.0, 9.01)}
PRACTICAL_BANDS = {"easy": (1.0, 2.5), "intermediate": (2.5, 3.3), "hard": (3.3, 9.01)}

# score the generator aims for (stop removing once reached)
GOALS = {"easy": 2.0, "intermediate": 2.9, "hard": 3.7}

DIFFICULTIES = ("easy", "intermediate", "hard")


def bands():
    return THEORETICAL_BANDS if USE_THEORETICAL_BANDS else PRACTICAL_BANDS


# ----------------------------------------------------------------------------
# Score / classification
# ----------------------------------------------------------------------------
def difficulty_score(board):
    """Average number of candidates over the empty cells (1 = trivial, 9 = wide open)."""
    sizes = [len(candidates(board, r, c))
             for r in range(9) for c in range(9) if board[r][c] == 0]
    if not sizes:
        return 1.0                       # full board: nothing left to decide
    return sum(sizes) / len(sizes)


def classify(board):
    """Difficulty label of a board from its score."""
    s = difficulty_score(board)
    for name in DIFFICULTIES:
        lo, hi = bands()[name]
        if lo <= s < hi:
            return name
    return "hard"


def count_empty(board):
    return sum(1 for row in board for v in row if v == 0)


# ----------------------------------------------------------------------------
# Generation
# ----------------------------------------------------------------------------
def generate_full_grid(seed=None):
    """Complete valid grid built by randomized backtracking."""
    rng = random.Random(seed)
    board = [[0] * 9 for _ in range(9)]

    def fill(pos):
        if pos == 81:
            return True
        r, c = divmod(pos, 9)
        vals = list(candidates(board, r, c))
        rng.shuffle(vals)                 # random order -> random grid
        for v in vals:
            board[r][c] = v
            if fill(pos + 1):
                return True
        board[r][c] = 0
        return False

    fill(0)
    return board


def _try_once(rng, low, high, goal):
    puzzle = generate_full_grid(rng.random())
    cells = [(r, c) for r in range(9) for c in range(9)]
    rng.shuffle(cells)
    for (r, c) in cells:
        keep = puzzle[r][c]
        puzzle[r][c] = 0
        if count_solutions(puzzle, limit=2) != 1 or difficulty_score(puzzle) >= high:
            puzzle[r][c] = keep          # undo: lost uniqueness or got too hard
            continue
        if difficulty_score(puzzle) >= goal:
            break
    return puzzle


def generate_puzzle(difficulty="easy", seed=None, max_attempts=30):
    """Return a uniquely-solvable puzzle whose score is inside the band of `difficulty`."""
    if difficulty not in DIFFICULTIES:
        raise ValueError("difficulty must be one of %s" % (DIFFICULTIES,))
    rng = random.Random(seed)
    low, high = bands()[difficulty]
    goal = max(GOALS[difficulty], low) if not USE_THEORETICAL_BANDS else (low + high) / 2

    best, best_gap = None, None
    for _ in range(max_attempts):
        p = _try_once(rng, low, high, goal)
        s = difficulty_score(p)
        if low <= s < high:
            return p
        gap = low - s if s < low else s - high   # keep the closest one as a fallback
        if best is None or gap < best_gap:
            best, best_gap = copy.deepcopy(p), gap
    return best
