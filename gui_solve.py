# =============================================================================
# FILE   : gui_solve.py
# OWNER  : Person A
# PURPOSE: GUI Mode 1: animate the AI solving a generated puzzle.
# =============================================================================
#
# CONTRACT (agreed signatures, board = 9x9 list of lists, 0 = empty):
#   Uses generate_puzzle(difficulty) (B) and solve_with_ac(board) (A)
#
# TODO CHECKLIST:
#   [ ] Draw 9x9 grid
#   [ ] Highlight the cell being assigned, show removed candidates
#   [ ] Play / Pause / Step controls and speed control
#   [ ] Show current AC-3 round and arc being revised
#
# NOTES / DECISIONS:
#   - (write design decisions here so you can explain them in the discussion)
