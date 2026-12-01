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
import backtracking as bt 

def build_variables()->list:
    variables =[
        (r,c) for r in range (9) for c in range(9)
    ]
    return variables


def build_peers(variables)->dict:

    peers = {}

    for r, c in variables:

        cell_peers = set()

        # same row
        for col in range(9):
            cell_peers.add((r, col))

        # same column
        for row in range(9):
            cell_peers.add((row, c))

        # same 3x3 box
        box_row , box_col = bt.box_start(r,c)
        

        for row in range(box_row, box_row + 3):
            for col in range(box_col, box_col + 3):
                cell_peers.add((row, col))

        # A cell is not its own peer
        cell_peers.discard((r, c))

        peers[(r, c)] = cell_peers

    return peers   

def build_arcs(variables,peers)->list:
    """
    Each arc is represented as (Xi, Xj)
    """
    
    queue=[]
    for pair in variables:
        for peer in peers[pair]:
            queue.append((pair,peer))
            
    return queue


def build_domains(board, variables)->dict:
    """
    Given cell  -> singleton domain {value}
    Empty cell  -> {1, 2, ..., 9}
    """

    domains = {}

    for r, c in variables:

        value = board[r][c]

        if value == 0:
            domains[(r, c)] = bt.DIGITS.copy()

        else:
            domains[(r, c)] = {value}

    return domains
        


def build_csp(board):
    """
    Build the complete Sudoku CSP model.
    """
    if not bt.is_valid_board(board):
        raise ValueError("Board is NOT Valid")

    variables = build_variables()

    peers = build_peers(variables)

    domains = build_domains(board, variables)

    arcs = build_arcs(variables, peers)

    csp = {
        "variables": variables,
        "domains": domains,
        "peers": peers,
        "arcs": arcs
    }

    return csp