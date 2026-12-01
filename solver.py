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
