# =============================================================================
# FILE: gui_input.py
# OWNER: Person B
# PURPOSE: Mode 2 - User enters a Sudoku board and AI solves it.
# =============================================================================

import sys
import threading
import tkinter as tk
from tkinter import messagebox
from tkinter import font as tkfont

from backtracking import is_solvable, find_conflicts, is_valid_board, candidates
from solver import solve_with_ac
from trace import print_ac3_event, print_solver_event

# Print the solving trace to the terminal (same format as trace.py).
TERMINAL_TRACE = True

# The full AC-3 trace is ~22 million lines (every arc prints its whole queue),
# so by default only revisions that removed values are printed (~1 million).
# Set to False to print every revision.
TRACE_ONLY_REMOVALS = True


# ---------------------------------------------------------------------------
# UI COLORS
# ---------------------------------------------------------------------------

BG = "#EEF2F7"
PANEL = "#FFFFFF"
TEXT = "#0F172A"
MUTED = "#64748B"
ACCENT = "#2563EB"
ACCENT_DARK = "#1D4ED8"
SUCCESS = "#16A34A"
ERROR = "#DC2626"
WARNING = "#D97706"
SLATE = "#475569"

LINE_THIN = "#CBD5E1"
LINE_THICK = "#0F172A"

CELL_BG = "#FFFFFF"
PEER_BG = "#F1F5F9"
SAME_BG = "#DBEAFE"
SELECT_BG = "#93C5FD"
CONFLICT_BG = "#FECACA"
AC3_BG = "#DCFCE7"
BT_BG = "#FEF3C7"
HINT_BG = "#E0F2FE"

CELL = 54
PAD = 6
BOARD_SIZE = CELL * 9 + PAD * 2

# Sample board from the assignment (0 = empty).
SAMPLE_BOARD = [
    [7, 9, 0, 0, 1, 3, 6, 0, 0],
    [4, 0, 0, 0, 7, 0, 3, 0, 0],
    [1, 0, 0, 2, 4, 0, 9, 7, 5],
    [5, 0, 0, 6, 0, 0, 2, 0, 7],
    [0, 7, 0, 0, 0, 1, 8, 0, 0],
    [8, 0, 6, 9, 2, 0, 5, 0, 0],
    [6, 0, 1, 0, 0, 2, 0, 5, 3],
    [3, 0, 0, 0, 0, 0, 4, 0, 9],
    [0, 2, 4, 0, 3, 5, 0, 0, 0],
]


def pick_font():
    """Choose the best available sans-serif font."""

    available = set(tkfont.families())

    for name in ("Segoe UI", "Inter", "SF Pro Display",
                 "Helvetica Neue", "Arial", "DejaVu Sans"):
        if name in available:
            return name

    return "TkDefaultFont"


class SudokuInputGUI:

    def __init__(self, root):

        self.root = root
        self.root.title("Sudoku AI Solver - Mode 2")
        self.root.geometry("930x640")
        self.root.minsize(900, 620)
        self.root.configure(bg=BG)

        self.font = pick_font()

        # Board state
        self.values = [[0] * 9 for _ in range(9)]
        self.kinds = {}            # (r, c) -> "ac3" | "bt" | "hint"
        self.conflicts = set()
        self.selected = (0, 0)

        self.original_board = None
        self.solution = None

        self.busy = False
        self.buttons = []

        self.status_var = tk.StringVar(
            value="Click a cell and type 1-9, then press Solve."
        )

        self.build_ui()
        self.draw()

        self.canvas.focus_set()
        self.root.bind("<Return>", lambda _e: self.validate_and_solve())

    # -----------------------------------------------------------------------
    # UI
    # -----------------------------------------------------------------------

    def build_ui(self):

        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True, padx=24, pady=20)

        # ---------------- Board ----------------

        left = tk.Frame(body, bg=BG)
        left.pack(side="left", anchor="n")

        self.canvas = tk.Canvas(
            left,
            width=BOARD_SIZE,
            height=BOARD_SIZE,
            bg=LINE_THICK,
            highlightthickness=0,
            takefocus=1
        )
        self.canvas.pack()

        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<Key>", self.on_key)
        self.canvas.bind("<Control-v>", self.on_paste)
        self.canvas.bind("<Control-V>", self.on_paste)
        self.canvas.bind("<Command-v>", self.on_paste)

        legend = tk.Frame(left, bg=BG)
        legend.pack(pady=(12, 0))

        for text, color in (
            ("■ Conflict", ERROR),
            ("■ Solved by AC-3", SUCCESS),
            ("■ Solved by Backtracking", WARNING),
        ):
            tk.Label(
                legend,
                text=text,
                bg=BG,
                fg=color,
                font=(self.font, 10)
            ).pack(side="left", padx=8)

        # ---------------- Side panel ----------------

        right = tk.Frame(body, bg=BG)
        right.pack(side="left", fill="both", expand=True, padx=(26, 0))

        tk.Label(
            right,
            text="Sudoku AI Solver",
            font=(self.font, 22, "bold"),
            bg=BG,
            fg=TEXT
        ).pack(anchor="w")

        tk.Label(
            right,
            text="Mode 2 - Enter your own puzzle",
            font=(self.font, 11),
            bg=BG,
            fg=MUTED
        ).pack(anchor="w", pady=(2, 14))

        # ---------------- Number pad ----------------

        pad_card = tk.Frame(right, bg=PANEL, padx=14, pady=12)
        pad_card.pack(fill="x")

        tk.Label(
            pad_card,
            text="Number pad",
            font=(self.font, 10, "bold"),
            bg=PANEL,
            fg=MUTED
        ).pack(anchor="w", pady=(0, 6))

        grid = tk.Frame(pad_card, bg=PANEL)
        grid.pack()

        for i in range(9):

            button = self.make_button(
                grid,
                str(i + 1),
                lambda d=i + 1: self.enter_digit(d),
                "#E2E8F0",
                "#CBD5E1",
                fg=TEXT,
                width=4,
                font_size=14,
                pady=6
            )
            button.grid(row=i // 3, column=i % 3, padx=3, pady=3)

        erase = self.make_button(
            grid,
            "Erase cell",
            lambda: self.enter_digit(0),
            "#E2E8F0",
            "#CBD5E1",
            fg=TEXT,
            width=4,
            font_size=10,
            pady=6
        )
        erase.grid(row=3, column=0, columnspan=3, sticky="ew", padx=3, pady=3)

        # ---------------- Actions ----------------

        actions = tk.Frame(right, bg=BG)
        actions.pack(fill="x", pady=(14, 0))

        solve = self.make_button(
            actions,
            "Validate & Solve",
            self.validate_and_solve,
            ACCENT,
            ACCENT_DARK,
            font_size=12,
            pady=10
        )
        solve.pack(fill="x")

        row = tk.Frame(actions, bg=BG)
        row.pack(fill="x", pady=(8, 0))

        for text, command, color, hover in (
            ("Check", self.check_board, SUCCESS, "#15803D"),
            ("Hint", self.give_hint, WARNING, "#B45309"),
            ("Clear", self.clear_board, SLATE, "#334155"),
        ):
            self.make_button(
                row, text, command, color, hover, pady=7
            ).pack(side="left", fill="x", expand=True, padx=(0, 6))

        row2 = tk.Frame(actions, bg=BG)
        row2.pack(fill="x", pady=(8, 0))

        for text, command in (
            ("Load Sample", self.load_sample),
            ("Paste Board", self.on_paste),
        ):
            self.make_button(
                row2, text, command, "#64748B", "#475569", pady=7
            ).pack(side="left", fill="x", expand=True, padx=(0, 6))

        # ---------------- Status ----------------

        status_card = tk.Frame(right, bg=PANEL, padx=14, pady=12)
        status_card.pack(fill="x", pady=(14, 0))

        tk.Label(
            status_card,
            text="Status",
            font=(self.font, 10, "bold"),
            bg=PANEL,
            fg=MUTED
        ).pack(anchor="w")

        self.status_label = tk.Label(
            status_card,
            textvariable=self.status_var,
            bg=PANEL,
            fg=TEXT,
            font=(self.font, 10),
            wraplength=330,
            justify="left"
        )
        self.status_label.pack(anchor="w", pady=(4, 0))

    def make_button(
        self,
        parent,
        text,
        command,
        color,
        hover,
        fg="white",
        width=None,
        font_size=10,
        pady=8,
        register=True
    ):

        options = {}

        if width is not None:
            options["width"] = width

        button = tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg=fg,
            activebackground=hover,
            activeforeground=fg,
            relief="flat",
            bd=0,
            cursor="hand2",
            font=(self.font, font_size, "bold"),
            pady=pady,
            takefocus=0,
            **options
        )

        button.bind(
            "<Enter>",
            lambda _e: button.config(bg=hover)
            if str(button["state"]) == "normal" else None
        )
        button.bind("<Leave>", lambda _e: button.config(bg=color))

        if register:
            self.buttons.append(button)

        return button

    def set_status(self, message, color=TEXT):

        self.status_var.set(message)
        self.status_label.config(fg=color)

    # -----------------------------------------------------------------------
    # Drawing
    # -----------------------------------------------------------------------

    def draw(self):

        canvas = self.canvas
        canvas.delete("all")

        sel_r, sel_c = self.selected
        sel_value = self.values[sel_r][sel_c]

        for r in range(9):
            for c in range(9):

                x0 = PAD + c * CELL
                y0 = PAD + r * CELL

                kind = self.kinds.get((r, c))
                value = self.values[r][c]

                same_box = (
                    r // 3 == sel_r // 3 and c // 3 == sel_c // 3
                )
                is_peer = (
                    r == sel_r or c == sel_c or same_box
                )

                if (r, c) in self.conflicts:
                    fill = CONFLICT_BG
                elif (r, c) == self.selected:
                    fill = SELECT_BG
                elif kind == "ac3":
                    fill = AC3_BG
                elif kind == "bt":
                    fill = BT_BG
                elif kind == "hint":
                    fill = HINT_BG
                elif sel_value and value == sel_value:
                    fill = SAME_BG
                elif is_peer:
                    fill = PEER_BG
                else:
                    fill = CELL_BG

                canvas.create_rectangle(
                    x0, y0, x0 + CELL, y0 + CELL,
                    fill=fill,
                    outline=""
                )

                if value:

                    if (r, c) in self.conflicts:
                        color = ERROR
                    elif kind == "ac3":
                        color = SUCCESS
                    elif kind == "bt":
                        color = WARNING
                    elif kind == "hint":
                        color = ACCENT
                    else:
                        color = TEXT

                    weight = "normal" if kind else "bold"

                    canvas.create_text(
                        x0 + CELL / 2,
                        y0 + CELL / 2,
                        text=str(value),
                        fill=color,
                        font=(self.font, 22, weight)
                    )

        # Grid lines: thin for cells, thick for the 3x3 boxes.
        for i in range(10):

            thick = i % 3 == 0

            colour = LINE_THICK if thick else LINE_THIN
            width = 3 if thick else 1

            pos = PAD + i * CELL

            canvas.create_line(
                PAD, pos, PAD + 9 * CELL, pos,
                fill=colour, width=width
            )
            canvas.create_line(
                pos, PAD, pos, PAD + 9 * CELL,
                fill=colour, width=width
            )

    # -----------------------------------------------------------------------
    # Input handling
    # -----------------------------------------------------------------------

    def on_click(self, event):

        self.canvas.focus_set()

        c = (event.x - PAD) // CELL
        r = (event.y - PAD) // CELL

        if 0 <= r < 9 and 0 <= c < 9:
            self.selected = (r, c)
            self.draw()

    def on_key(self, event):

        # Let Ctrl/Cmd shortcuts (paste) reach their own bindings.
        if event.state & 0x4:
            return None

        key = event.keysym

        r, c = self.selected

        moves = {
            "Up": (-1, 0),
            "Down": (1, 0),
            "Left": (0, -1),
            "Right": (0, 1)
        }

        if key in moves:
            dr, dc = moves[key]
            self.selected = ((r + dr) % 9, (c + dc) % 9)
            self.draw()
            return "break"

        if key in ("Return", "KP_Enter"):
            return None

        if event.char and event.char in "123456789":
            self.enter_digit(int(event.char))
            return "break"

        if key in ("BackSpace", "Delete", "space") or event.char == "0":
            self.enter_digit(0)
            return "break"

        return "break"

    def enter_digit(self, digit):

        if self.busy:
            return

        r, c = self.selected

        self.values[r][c] = digit

        self.after_edit()

        self.canvas.focus_set()

    def after_edit(self):

        # Any edit makes the old solution colouring stale.
        self.kinds.clear()
        self.solution = None

        board = self.read_board()

        self.conflicts = find_conflicts(board)

        if self.conflicts:
            self.set_status(
                f"Invalid input: {len(self.conflicts)} conflicting cells.",
                ERROR
            )
        else:
            filled = sum(1 for row in board for v in row if v)
            self.set_status(
                f"No immediate conflicts. Filled cells: {filled} / 81."
            )

        self.draw()

    # -----------------------------------------------------------------------
    # Read / write board
    # -----------------------------------------------------------------------

    def read_board(self):

        return [row.copy() for row in self.values]

    def write_board(self, board):

        self.values = [row.copy() for row in board]

    def get_conflicting_cells(self, board):

        return find_conflicts(board)

    def is_complete(self, board):

        return all(
            board[r][c] != 0
            for r in range(9)
            for c in range(9)
        )

    # -----------------------------------------------------------------------
    # Background work (keeps the window responsive on hard puzzles)
    # -----------------------------------------------------------------------

    def set_busy(self, busy):

        self.busy = busy

        state = "disabled" if busy else "normal"

        for button in self.buttons:
            button.config(state=state)

    def run_async(self, work, done):

        if self.busy:
            return

        self.set_busy(True)

        result = {}

        def target():
            try:
                result["value"] = work()
            except Exception as exc:
                result["error"] = exc

        thread = threading.Thread(target=target, daemon=True)
        thread.start()

        self.poll_worker(thread, result, done)

    def poll_worker(self, thread, result, done):

        try:
            if not self.root.winfo_exists():
                return
        except tk.TclError:
            return

        if thread.is_alive():
            self.root.after(
                40, self.poll_worker, thread, result, done
            )
            return

        self.set_busy(False)

        done(result)

    # -----------------------------------------------------------------------
    # Terminal trace (same output format as trace.py)
    # -----------------------------------------------------------------------

    def print_trace_to_terminal(self, trace):

        if not TERMINAL_TRACE:
            return

        print("=" * 50)
        print("             SUDOKU SOLVING TRACE")
        print("=" * 50)

        for event in trace:

            if "round" in event:

                if TRACE_ONLY_REMOVALS and not event["recently removed"]:
                    continue

                print_ac3_event(event)

            elif "type" in event:
                print_solver_event(event)

        print("\n" + "=" * 50)
        print("             END OF TRACE")
        print("=" * 50)

        sys.stdout.flush()

    # -----------------------------------------------------------------------
    # Validate and solve
    # -----------------------------------------------------------------------

    def validate_and_solve(self):

        if self.busy:
            return

        board = self.read_board()

        conflicts = self.get_conflicting_cells(board)

        if conflicts:

            self.conflicts = conflicts
            self.draw()

            self.set_status(
                "Cannot solve: the board contains conflicts.",
                ERROR
            )

            messagebox.showerror(
                "Invalid Sudoku",
                "Some numbers violate Sudoku constraints.\n"
                "Check the red cells."
            )

            return

        self.original_board = [row.copy() for row in board]

        self.set_status("Solving with AC-3 and Backtracking...")

        def work():

            solved_board, trace = solve_with_ac(
                [row.copy() for row in board]
            )

            # Printed from the worker thread so the window stays responsive.
            self.print_trace_to_terminal(trace)

            return solved_board, trace

        self.run_async(work, self.on_solve_done)

    def on_solve_done(self, result):

        if "error" in result:

            self.set_status("Solver error.", ERROR)

            messagebox.showerror("Solver Error", str(result["error"]))
            return

        solved_board, trace = result["value"]

        if solved_board is None:

            self.set_status("The board has no valid solution.", ERROR)

            messagebox.showerror(
                "Unsolvable Puzzle",
                "No valid solution exists for this board."
            )

            return

        if not self.is_complete(solved_board) or \
                not is_valid_board(solved_board):

            self.set_status("The solver returned an invalid board.", ERROR)

            messagebox.showerror(
                "Solver Error",
                "The solver returned an invalid Sudoku board."
            )

            return

        for r in range(9):
            for c in range(9):

                given = self.original_board[r][c]

                if given != 0 and solved_board[r][c] != given:

                    self.set_status("The solver changed a given cell.", ERROR)

                    messagebox.showerror(
                        "Solver Error",
                        "The solution does not match the given numbers."
                    )
                    return

        self.solution = solved_board

        backtrack_cells = self.cells_from_trace(trace, "fallback_assignments")
        ac_cells = self.cells_from_trace(trace, "ac_assignments")

        self.display_solution(solved_board, backtrack_cells)

        self.set_status(
            "Solved successfully! "
            f"AC-3 filled {len(ac_cells)} cells, "
            f"Backtracking filled {len(backtrack_cells)} cells. "
            f"Trace events: {len(trace)}.",
            SUCCESS
        )

    def cells_from_trace(self, trace, event_type):

        cells = set()

        for event in trace:
            if event.get("type") == event_type:
                for item in event["assignments"]:
                    cells.add(tuple(item["cell"]))

        return cells

    # -----------------------------------------------------------------------
    # Display solution
    # -----------------------------------------------------------------------

    def display_solution(self, solved_board, backtrack_cells=None):

        if backtrack_cells is None:
            backtrack_cells = set()

        self.write_board(solved_board)

        self.kinds = {}
        self.conflicts = set()

        for r in range(9):
            for c in range(9):

                if self.original_board[r][c] == 0:

                    self.kinds[(r, c)] = (
                        "bt" if (r, c) in backtrack_cells else "ac3"
                    )

        self.draw()

    # -----------------------------------------------------------------------
    # Check button (Bonus)
    # -----------------------------------------------------------------------

    def check_board(self):

        if self.busy:
            return

        board = self.read_board()

        conflicts = self.get_conflicting_cells(board)

        if conflicts:

            self.conflicts = conflicts
            self.draw()

            self.set_status(
                f"Incorrect board: {len(conflicts)} conflicting cells.",
                ERROR
            )

            messagebox.showwarning(
                "Conflicts Found",
                "Some numbers violate Sudoku rules."
            )

            return

        self.conflicts = set()
        self.draw()

        if self.is_complete(board) and is_valid_board(board):

            self.set_status(
                "Correct! The Sudoku is completely solved.",
                SUCCESS
            )

            messagebox.showinfo(
                "Correct",
                "All Sudoku constraints are satisfied."
            )

            return

        self.set_status("Checking whether the current board is solvable...")

        self.run_async(
            lambda: is_solvable(board),
            self.on_check_done
        )

    def on_check_done(self, result):

        if "error" in result:

            self.set_status("Check failed.", ERROR)

            messagebox.showerror("Check Error", str(result["error"]))
            return

        if not result["value"]:

            self.set_status(
                "The current board cannot lead to a valid solution.",
                ERROR
            )

            messagebox.showwarning(
                "Invalid Puzzle",
                "No solution exists for the current board."
            )

            return

        self.set_status(
            "No conflicts found. The current board is solvable, "
            "but it is not complete yet.",
            SUCCESS
        )

        messagebox.showinfo(
            "Board Check",
            "No conflicts found.\n"
            "The current board can still be solved."
        )

    # -----------------------------------------------------------------------
    # Hint button (Bonus)
    # -----------------------------------------------------------------------

    def give_hint(self):

        if self.busy:
            return

        board = self.read_board()

        conflicts = self.get_conflicting_cells(board)

        if conflicts:

            self.conflicts = conflicts
            self.draw()

            messagebox.showwarning(
                "Invalid Board",
                "Fix the conflicts before requesting a hint."
            )

            return

        if self.is_complete(board):

            messagebox.showinfo("Hint", "The board is already complete.")
            return

        self.set_status("Looking for a hint...")

        self.run_async(
            lambda: solve_with_ac([row.copy() for row in board]),
            lambda result: self.on_hint_done(board, result)
        )

    def on_hint_done(self, board, result):

        if "error" in result or result["value"][0] is None:

            self.set_status("Could not generate a hint.", ERROR)

            messagebox.showwarning(
                "Unsolvable",
                "The current board has no solution."
            )

            return

        solved_board = result["value"][0]

        # Hint the most constrained empty cell (easiest next move).
        best_cell = None
        best_size = 10

        for r in range(9):
            for c in range(9):

                if board[r][c] == 0:

                    size = len(candidates(board, r, c))

                    if size < best_size:
                        best_size = size
                        best_cell = (r, c)

        r, c = best_cell

        self.values[r][c] = solved_board[r][c]

        self.kinds = {(r, c): "hint"}
        self.conflicts = set()
        self.selected = (r, c)
        self.solution = None

        self.draw()

        self.set_status(
            f"Hint: R{r + 1}C{c + 1} = {solved_board[r][c]}",
            SUCCESS
        )

    # -----------------------------------------------------------------------
    # Sample / paste / clear
    # -----------------------------------------------------------------------

    def load_sample(self):

        if self.busy:
            return

        self.original_board = None
        self.solution = None

        self.write_board(SAMPLE_BOARD)

        self.after_edit()

        self.set_status("Sample board loaded. Press Validate & Solve.")

        self.canvas.focus_set()

    def on_paste(self, _event=None):

        if self.busy:
            return "break"

        try:
            text = self.root.clipboard_get()
        except tk.TclError:
            self.set_status("The clipboard is empty.", ERROR)
            return "break"

        # Digits count as cells; '.', '-', '_' mean an empty cell.
        digits = [
            "0" if ch in ".-_" else ch
            for ch in text
            if ch.isdigit() or ch in ".-_"
        ]

        if len(digits) != 81:

            self.set_status(
                f"Paste needs exactly 81 cells, got {len(digits)}.",
                ERROR
            )
            return "break"

        board = [
            [int(digits[r * 9 + c]) for c in range(9)]
            for r in range(9)
        ]

        self.original_board = None

        self.write_board(board)

        self.after_edit()

        self.canvas.focus_set()

        return "break"

    def clear_board(self):

        if self.busy:
            return

        self.write_board([[0] * 9 for _ in range(9)])

        self.original_board = None
        self.solution = None
        self.kinds = {}
        self.conflicts = set()
        self.selected = (0, 0)

        self.draw()

        self.set_status("Board cleared. Enter a new Sudoku puzzle.")

        self.canvas.focus_set()


# ---------------------------------------------------------------------------
# Application entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":

    root = tk.Tk()
    app = SudokuInputGUI(root)
    root.mainloop()