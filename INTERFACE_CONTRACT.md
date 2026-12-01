# Interface Contract (board = 9x9 list of lists, 0 = empty)
| Function | Returns | Owner |
|---|---|---|
| is_valid_board(board) | True if no direct conflicts | B |
| backtrack_solve(board) | solved board or None | B |
| is_solvable(board) | bool (validates user input) | B |
| generate_puzzle(difficulty) | solvable board | B |
| build_csp(board) | CSP with initial domains | A |
| ac3(csp, trace) | enforce arc consistency, log steps | A |
| solve_with_ac(board) | (solved board, trace) | A |
| print_trace(trace) | prints AC tree | A |
