# =============================================================================
# FILE   : csp.py
# OWNER  : Person A
# PURPOSE: CSP model: 81 variables, domains as sets, peer lists, arc list.
# =============================================================================
#
# CONTRACT (agreed signatures, board = 9x9 list of lists, 0 = empty):
#   build_csp(board) -> csp object (domains, peers, arcs)
#
# TODO CHECKLIST:
#   [ ] 20 peers per cell (row + column + box, no duplicates)
#   [ ] 1,620 directed arcs
#   [ ] Initial domains: singleton for given cells, {1..9} for empty cells
#   [ ] Helper to copy domains (needed by the backtracking fallback)
#
# NOTES / DECISIONS:
#   - (write design decisions here so you can explain them in the discussion)
