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
from collections import deque

def revise(csp,cellA,cellB):
    domains=csp["domains"]
    removed=[]
    for vA in domains[cellA].copy():
        consistent=False
        for vB in domains[cellB].copy():
            if vA!=vB:
                consistent=True
                break
        if not consistent :
            domains[cellA].remove(vA)
            removed.append(vA) 
    
    return removed

def ac3(csp,trace=None):
    queue=deque(csp["arcs"])
    domains = csp["domains"]
    peers = csp["peers"]

    round_number = 0 
    
    while queue:
        cellA , cellB =queue.popleft()
        round_number+=1
        removed=revise(csp,cellA,cellB)
        
        # If domain became empty, CSP is inconsistent
        if not domains[cellA]:
            return False
        
        added=[]
        if removed :
            for peer in peers[cellA]:
                if peer !=cellB:
                    added.append((peer,cellA))
                    queue.append((peer,cellA))  
                    
        # Record the revision in trace
        if trace is not None:
            trace.append({
                "round": round_number,
                "arc": (cellA, cellB),
                "recently removed": removed,
                "domain_after": domains[cellA].copy(),
                "recently added to queue":added,
                "full queue":list(queue)
            })
            
    return True          
                
                