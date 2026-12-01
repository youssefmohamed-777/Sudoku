# =============================================================================
# FILE   : solver.py
# OWNER  : Person A
# PURPOSE: Solve loop: AC-3 -> assign singletons -> repeat; fallback if stalled.
# =============================================================================
#
# CONTRACT (agreed signatures, board = 9x9 list of lists, 0 = empty):
#   solve_with_ac(board) -> (solved_board, trace)
#
# TODO CHECKLIST:
#   [ ] Loop until board is full or no change
#   [ ] Fallback to backtracking guided by reduced domains (document in report)
#   [ ] Record which cells were assigned by AC vs. by fallback
#   [ ] Return the trace for printing and for the GUI
#
# NOTES / DECISIONS:
#   - (write design decisions here so you can explain them in the discussion)

# solver.py

from copy import deepcopy

from csp import build_csp
from ac3 import ac3

from backtracking import (
    backtrack_solve,
    is_valid_board
)

def copy_board(board):
    """
    Return an independent copy of the Sudoku board.
    """

    return deepcopy(board)



def assign_singletons(board, domains):
    """
    Assign cells whose domains contain exactly one value and were empty.

    Returns:
        List of assigned cells and values.
    """

    assignments = []

    for (r, c), domain in domains.items():

        if board[r][c] == 0 and len(domain) == 1:

            value = next(iter(domain))

            board[r][c] = value

            assignments.append({
                "cell": (r, c),
                "value": value
            })

    return assignments


def record_fallback_assignments(board_before, solved_board):
    """
    Record cells assigned by backtracking.
    """

    assignments = []

    for r in range(9):
        for c in range(9):

            if board_before[r][c] == 0 and solved_board[r][c] != 0:

                assignments.append({
                    "cell": (r, c),
                    "value": solved_board[r][c]
                })

    return assignments



def solve_with_ac(board):
    """
    Solve Sudoku using AC-3 first,
    then Backtracking as a fallback.

    Returns:
        (solved_board, trace)

        solved_board -> Solved board or None
        trace        -> Execution history
    """

    # Step 1: Preserve the original board
    working_board = copy_board(board)

    # Trace storage
    trace = []

    # Step 2: Build CSP
    csp = build_csp(working_board)

    trace.append({
        "type": "csp_built",
        "variables": len(csp["variables"]),
        "arcs": len(csp["arcs"])
    })

    # Step 3: Run AC-3
    consistent = ac3(csp, trace)

    trace.append({
        "type": "ac3_finished",
        "consistent": consistent
    })

    # Step 4: Check consistency
    if not consistent:

        trace.append({
            "type": "failure",
            "reason": "AC-3 detected an empty domain."
        })

        return None, trace

    # Step 5: Assign singleton domains
    ac_assignments = assign_singletons(
        working_board,
        csp["domains"]
    )

    trace.append({
        "type": "ac_assignments",
        "assignments": ac_assignments
    })

    # Step 6: Check if board is completely solved
    if all(
        working_board[r][c] != 0
        for r in range(9)
        for c in range(9)
    ):

        if is_valid_board(working_board):

            trace.append({
                "type": "solved_by_ac3"
            })

            return working_board, trace

        return None, trace

    # Step 7: AC-3 stalled, use Backtracking
    trace.append({
        "type": "fallback_started",
        "reason": "AC-3 could not solve all cells."
    })

    board_before_fallback = copy_board(working_board)

    # Preserve the reduced domains from AC-3
    reduced_domains = {
        cell: domain.copy()
        for cell, domain in csp["domains"].items()
    }

    solved_board = backtrack_solve(
        working_board,
        domains=reduced_domains
    )

    # Step 8: Check Backtracking result
    if solved_board is None:

        trace.append({
            "type": "failure",
            "reason": "Backtracking could not find a solution."
        })

        return None, trace

    # Step 9: Record fallback assignments
    fallback_assignments = record_fallback_assignments(
        board_before_fallback,
        solved_board
    )

    trace.append({
        "type": "fallback_assignments",
        "assignments": fallback_assignments
    })

    trace.append({
        "type": "solved_by_backtracking"
    })

    return solved_board, trace
