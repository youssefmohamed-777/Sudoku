# Tests for backtracking.py and generator.py (Person B). Run: pytest
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backtracking import (is_valid_board, backtrack_solve, is_solvable,
                          count_solutions, find_conflicts)
from generator import (generate_puzzle, generate_full_grid, count_empty, difficulty_score,
                       classify, bands, DIFFICULTIES)

ASSIGNMENT = [
    [7,9,0,0,1,3,6,0,0], [4,0,0,0,7,0,3,0,0], [1,0,0,2,4,0,9,7,5],
    [5,0,0,6,0,0,2,0,7], [0,7,0,0,0,1,8,0,0], [8,0,6,9,2,0,5,0,0],
    [6,0,1,0,0,2,0,5,3], [3,0,0,0,0,0,4,0,9], [0,2,4,0,3,5,0,0,0],
]

def _complete(b):
    full = set(range(1, 10))
    rows = all(set(r) == full for r in b)
    cols = all({b[r][c] for r in range(9)} == full for c in range(9))
    boxes = all({b[r][c] for r in range(br, br+3) for c in range(bc, bc+3)} == full
                for br in (0, 3, 6) for bc in (0, 3, 6))
    return rows and cols and boxes

def test_empty_board_valid_and_solvable():
    assert is_valid_board([[0]*9 for _ in range(9)])
    assert is_solvable([[0]*9 for _ in range(9)])

def test_row_conflict_rejected():
    b = [[0]*9 for _ in range(9)]
    b[0][0] = b[0][5] = 5
    assert not is_valid_board(b)
    assert find_conflicts(b) == {(0, 0), (0, 5)}

def test_box_conflict_rejected():
    b = [[0]*9 for _ in range(9)]
    b[0][0] = b[2][2] = 3
    assert not is_valid_board(b)

def test_bad_shape_or_values_rejected():
    assert not is_valid_board([[0]*9 for _ in range(8)])
    b = [[0]*9 for _ in range(9)]; b[4][4] = 10
    assert not is_valid_board(b)

def test_valid_but_unsolvable_board():
    # no direct conflict, but cell (0,8) has no candidate left
    b = [[0]*9 for _ in range(9)]
    b[0][:8] = [1,2,3,4,5,6,7,8]
    b[1][8] = 9
    assert is_valid_board(b)
    assert not is_solvable(b)
    assert backtrack_solve(b) is None

def test_assignment_board_solved_correctly():
    sol = backtrack_solve(ASSIGNMENT)
    assert sol is not None and _complete(sol)
    for r in range(9):
        for c in range(9):
            if ASSIGNMENT[r][c]:
                assert sol[r][c] == ASSIGNMENT[r][c]

def test_input_not_modified():
    before = [row[:] for row in ASSIGNMENT]
    backtrack_solve(ASSIGNMENT)
    assert ASSIGNMENT == before

def test_domains_restrict_search():
    # on a UNIQUE puzzle, forbidding the true value of one cell must make it unsolvable
    puzzle = generate_puzzle("easy", seed=5)
    sol = backtrack_solve(puzzle)
    r, c = next((r, c) for r in range(9) for c in range(9) if puzzle[r][c] == 0)
    wrong = {(r, c): {v for v in range(1, 10) if v != sol[r][c]}}
    assert backtrack_solve(puzzle, domains=wrong) is None

def test_full_grid_is_valid_and_complete():
    assert _complete(generate_full_grid(seed=1))

def test_generated_puzzles_solvable_and_unique():
    for diff in DIFFICULTIES:
        p = generate_puzzle(diff, seed=7)
        assert is_valid_board(p)
        assert count_solutions(p, 2) == 1

def test_score_range_and_full_board():
    assert difficulty_score([[0]*9 for _ in range(9)]) == 9.0     # nothing given -> 9
    assert difficulty_score(generate_full_grid(seed=2)) == 1.0    # full board -> 1

def test_score_inside_band_and_classified():
    for diff in DIFFICULTIES:
        p = generate_puzzle(diff, seed=11)
        lo, hi = bands()[diff]
        assert lo <= difficulty_score(p) < hi
        assert classify(p) == diff

def test_harder_has_higher_score():
    s = [difficulty_score(generate_puzzle(d, seed=4)) for d in DIFFICULTIES]
    assert s[0] < s[1] < s[2]
    e = [count_empty(generate_puzzle(d, seed=4)) for d in DIFFICULTIES]
    assert e[0] < e[2]

