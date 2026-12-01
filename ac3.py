# =============================================================================
# FILE   : ac3.py
# OWNER  : Person A
# PURPOSE: revise(xi, xj) and the AC-3 queue loop; logs every step to the trace.
# =============================================================================
#
# CONTRACT (agreed signatures, board = 9x9 list of lists, 0 = empty):
#   ac3(csp, trace) -> True if consistent, False if a domain became empty
#
# TODO CHECKLIST:
#   [ ] revise: remove values of Xi with no supporting value in Xj
#   [ ] Queue loop: re-enqueue neighbours of Xi when its domain shrinks
#   [ ] Log: round, arc, removed value, domain after
#   [ ] Detect empty domain (inconsistent puzzle)
#
# NOTES / DECISIONS:
#   - (write design decisions here so you can explain them in the discussion)
