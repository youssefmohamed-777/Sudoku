# =============================================================================
# FILE   : trace.py
# OWNER  : Person A
# PURPOSE: Arc-consistency trace storage and readable tree printing.
# =============================================================================
#
# CONTRACT (agreed signatures, board = 9x9 list of lists, 0 = empty):
#   print_trace(trace) -> prints the tree (round -> arc -> removal)
#
# TODO CHECKLIST:
#   [ ] Trace data structure (rounds, arcs revised, removals, assignments)
#   [ ] Text tree output for the report's sample runs
#   [ ] Export trace to a text file in results/
#   [ ] Provide step-by-step access for GUI Mode 1
#
# NOTES / DECISIONS:
#   - (write design decisions here so you can explain them in the discussion)
def format_cell(cell):
    """
    Convert (row, column) to human-readable coordinates.
    """

    r, c = cell

    return f"R{r + 1}C{c + 1}"


def format_domain(domain):
    """
    Display a domain in sorted order.
    """

    return "{" + ", ".join(map(str, sorted(domain))) + "}"




def print_ac3_event(event):
    """
    Print one AC-3 revision event.
    """

    xi, xj = event["arc"]

    print(f"\nRound {event['round']}")
    print(f"Arc: {format_cell(xi)} -> {format_cell(xj)}")

    # 1. Recently removed values
    removed = event["recently removed"]

    if removed:
        print(f"Recently Removed values: {removed}")
    else:
        print("Recently Removed values: None")

    # 2. Domain after revision
    print(
        "Domain after revision:",
        format_domain(event["domain_after"])
    )

    # 3. Recently added arcs to queue
    added = event["recently added to queue"]

    if added:
        print("Recently Added Arcs to Queue:")
        for arc in added:
            cellA, cellB = arc
            print(
                f"  {format_cell(cellA)} -> {format_cell(cellB)}"
            )
    else:
        print("Recently Added Arcs to Queue: None")

    # 4. Full queue after revision
    queue = event["full queue"]

    print(f"Full Queue ({len(queue)} arcs):")

    if queue:
        for cellA, cellB in queue:
            print(
                f"  {format_cell(cellA)} -> {format_cell(cellB)}"
            )
    else:
        print("  Empty")
        
        
        
def print_solver_event(event):
    """
    Print one solver event.
    """

    event_type = event["type"]

    print(f"\n[{event_type.upper()}]")

    if event_type == "csp_built":

        print("CSP model created successfully.")
        print("Variables:", event["variables"])
        print("Arcs:", event["arcs"])

    elif event_type == "ac3_finished":

        print("AC-3 finished.")
        print("Consistent:", event["consistent"])

    elif event_type == "ac_assignments":

        assignments = event["assignments"]

        print("Cells assigned by AC-3:", len(assignments))

        for item in assignments:

            print(
                f"{format_cell(item['cell'])} = {item['value']}"
            )

    elif event_type == "fallback_started":

        print("Backtracking fallback started.")
        print("Reason:", event["reason"])

    elif event_type == "fallback_assignments":

        assignments = event["assignments"]

        print("Cells assigned by Backtracking:", len(assignments))

        for item in assignments:

            print(
                f"{format_cell(item['cell'])} = {item['value']}"
            )

    elif event_type == "solved_by_ac3":

        print("Sudoku solved using AC-3!")

    elif event_type == "solved_by_backtracking":

        print("Sudoku solved using Backtracking!")

    elif event_type == "failure":

        print("Solving failed.")
        print("Reason:", event["reason"])
        
        
def print_trace(trace):
    """
    Print the complete solving trace.
    """

    print("=" * 50)
    print("             SUDOKU SOLVING TRACE")
    print("=" * 50)

    for event in trace:

        # AC-3 event
        if "round" in event:
            print_ac3_event(event)

        # Solver event
        elif "type" in event:
            print_solver_event(event)

    print("\n" + "=" * 50)
    print("             END OF TRACE")
    print("=" * 50)
    
    
def get_trace_step(trace, step_index):
    """
    Return one trace event by its index.

    Index starts from zero.
    """

    if not 0 <= step_index < len(trace):
        return None

    return trace[step_index]