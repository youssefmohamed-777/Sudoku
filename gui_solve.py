# =============================================================================
# FILE: gui_solve.py
# OWNER: Person A
# PURPOSE: Mode 1 - Generate a Sudoku puzzle and animate the AI solving it.
# =============================================================================

import sys
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter import font as tkfont

from generator import generate_puzzle
from solver import solve_with_ac
from trace import print_ac3_event, print_solver_event, format_cell

# Print every animation step to the terminal too (same format as trace.py).
TERMINAL_TRACE = True


# ---------------------------------------------------------------------------
# UI COLORS
# ---------------------------------------------------------------------------

BG = "#EEF2F7"
PANEL = "#FFFFFF"
TEXT = "#0F172A"
MUTED = "#64748B"
ACCENT = "#2563EB"
SUCCESS = "#16A34A"
WARNING = "#D97706"
ERROR = "#DC2626"
HIGHLIGHT = "#DBEAFE"
NEIGHBOR = "#FEF9C3"
ASSIGNED = "#DCFCE7"
BACKTRACK = "#FEF3C7"
GIVEN = "#E2E8F0"
BORDER = "#CBD5E1"

LINE_THIN = "#CBD5E1"
LINE_THICK = "#0F172A"

CELL = 50
PAD = 6
BOARD_SIZE = CELL * 9 + PAD * 2


def pick_font():
    """Choose the best available sans-serif font."""

    available = set(tkfont.families())

    for name in ("Segoe UI", "Inter", "SF Pro Display",
                 "Helvetica Neue", "Arial", "DejaVu Sans"):
        if name in available:
            return name

    return "TkDefaultFont"


class SudokuSolveGUI:

    def __init__(self, root):
        self.root = root
        self.root.title("Sudoku AI Solver - Mode 1")
        self.root.geometry("1010x690")
        self.root.minsize(960, 670)
        self.root.configure(bg=BG)

        self.board = [[0 for _ in range(9)] for _ in range(9)]
        self.initial_board = None
        self.solution = None
        self.trace = []
        self.steps = []
        self.step_index = 0

        # (row, col) -> "AC-3" or "Backtracking" for every filled cell.
        self.assigned_source = {}

        # Number of cells filled by each method (taken from the trace).
        self.ac_count = 0
        self.bt_count = 0

        self.playing = False
        self.after_id = None
        self.busy = False

        self.font = pick_font()

        self.difficulty = tk.StringVar(value="easy")
        self.speed = tk.IntVar(value=500)
        self.only_removals = tk.BooleanVar(value=True)

        self.status_var = tk.StringVar(
            value="Generate a puzzle to start."
        )
        self.arc_var = tk.StringVar(value="Arc: -")
        self.removed_var = tk.StringVar(value="Removed values: -")
        self.domain_var = tk.StringVar(value="Domain after revision: -")
        self.queue_var = tk.StringVar(value="Queue size: -")
        self.progress_var = tk.StringVar(value="Step: 0 / 0")

        self.build_ui()

        # Keyboard shortcuts.
        self.root.bind("<space>", lambda _e: self.toggle_play())
        self.root.bind("<Right>", lambda _e: self.step())
        self.root.bind("<Left>", lambda _e: self.step_back())

    # -----------------------------------------------------------------------
    # UI
    # -----------------------------------------------------------------------

    def build_ui(self):

        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True, padx=24, pady=18)

        # ---------------- Board ----------------

        left = tk.Frame(body, bg=BG)
        left.pack(side="left", anchor="n")

        self.canvas = tk.Canvas(
            left,
            width=BOARD_SIZE,
            height=BOARD_SIZE,
            bg=LINE_THICK,
            highlightthickness=0
        )
        self.canvas.pack()

        legend = tk.Frame(left, bg=BG)
        legend.pack(pady=(10, 0))

        for text, color in (
            ("■ Revised cell", ACCENT),
            ("■ Supporting cell", WARNING),
        ):
            tk.Label(
                legend, text=text, fg=color, bg=BG,
                font=(self.font, 10)
            ).pack(side="left", padx=8)

        legend2 = tk.Frame(left, bg=BG)
        legend2.pack()

        for text, color in (
            ("■ Assigned by AC-3", SUCCESS),
            ("■ Assigned by Backtracking", WARNING),
        ):
            tk.Label(
                legend2, text=text, fg=color, bg=BG,
                font=(self.font, 10)
            ).pack(side="left", padx=8)

        # ---------------- Side panel ----------------

        right = tk.Frame(body, bg=BG)
        right.pack(side="left", fill="both", expand=True, padx=(24, 0))

        tk.Label(
            right,
            text="Sudoku AI Solver",
            font=(self.font, 22, "bold"),
            bg=BG,
            fg=TEXT
        ).pack(anchor="w")

        tk.Label(
            right,
            text="Mode 1 - Visualize AC-3 and Backtracking",
            font=(self.font, 11),
            bg=BG,
            fg=MUTED
        ).pack(anchor="w", pady=(2, 8))

        # ---------------- Generation controls ----------------

        generation = self.make_panel(right, "Puzzle")

        row = tk.Frame(generation, bg=PANEL)
        row.pack(fill="x")

        self.difficulty_box = ttk.Combobox(
            row,
            textvariable=self.difficulty,
            values=("easy", "intermediate", "hard"),
            state="readonly",
            width=14,
            font=(self.font, 11)
        )
        self.difficulty_box.pack(side="left")

        self.generate_button = self.make_button(
            row,
            "Generate & Solve",
            self.generate_and_solve,
            ACCENT,
            "#1D4ED8",
            pady=6
        )
        self.generate_button.pack(side="left", padx=(10, 0), fill="x", expand=True)

        # ---------------- Playback controls ----------------

        playback = self.make_panel(right, "Playback")

        buttons = tk.Frame(playback, bg=PANEL)
        buttons.pack(fill="x")

        self.play_button = self.make_button(
            buttons, "Play", self.play, SUCCESS, "#15803D", pady=6
        )
        self.play_button.pack(side="left", fill="x", expand=True, padx=(0, 4))

        for text, command, color, hover in (
            ("Pause", self.pause, WARNING, "#B45309"),
            ("Back", self.step_back, "#64748B", "#475569"),
            ("Step", self.step, ACCENT, "#1D4ED8"),
            ("Finish", self.finish, "#7C3AED", "#6D28D9"),
            ("Reset", self.reset_animation, "#475569", "#334155"),
        ):
            self.make_button(
                buttons, text, command, color, hover, pady=6
            ).pack(side="left", fill="x", expand=True, padx=4)

        speed_row = tk.Frame(playback, bg=PANEL)
        speed_row.pack(fill="x", pady=(8, 0))

        tk.Label(
            speed_row,
            text="Speed (ms/step)",
            bg=PANEL,
            fg=MUTED,
            font=(self.font, 10)
        ).pack(side="left")

        tk.Scale(
            speed_row,
            from_=50,
            to=2000,
            resolution=50,
            orient="horizontal",
            variable=self.speed,
            bg=PANEL,
            highlightthickness=0,
            troughcolor="#DBEAFE",
            showvalue=True
        ).pack(side="left", fill="x", expand=True, padx=(10, 0))

        tk.Checkbutton(
            playback,
            text="Show only revisions that remove values",
            variable=self.only_removals,
            command=self.on_filter_changed,
            bg=PANEL,
            fg=TEXT,
            activebackground=PANEL,
            selectcolor=PANEL,
            font=(self.font, 10)
        ).pack(anchor="w")

        # ---------------- AC-3 information ----------------

        info = self.make_panel(right, "Arc Consistency Details")

        self.make_info_label(info, self.arc_var, bold=True)
        self.make_info_label(info, self.removed_var)
        self.make_info_label(info, self.domain_var)
        self.make_info_label(info, self.queue_var)

        # ---------------- Status ----------------

        status = self.make_panel(right, "Solver Status")

        self.make_info_label(status, self.status_var, bold=True)
        self.make_info_label(status, self.progress_var)

        self.progress_bar = ttk.Progressbar(
            status,
            orient="horizontal",
            mode="determinate",
            maximum=1,
            value=0
        )
        self.progress_bar.pack(fill="x", pady=(2, 0))

        tk.Label(
            right,
            text="Shortcuts: Space = play/pause, Right = step, Left = back",
            bg=BG,
            fg=MUTED,
            font=(self.font, 9)
        ).pack(anchor="w", pady=(6, 0))

    def make_button(self, parent, text, command, color, hover, pady=8):

        button = tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg="white",
            activebackground=hover,
            activeforeground="white",
            relief="flat",
            bd=0,
            cursor="hand2",
            font=(self.font, 10, "bold"),
            pady=pady,
            takefocus=0
        )

        button.bind(
            "<Enter>",
            lambda _e: button.config(bg=hover)
            if str(button["state"]) == "normal" else None
        )
        button.bind("<Leave>", lambda _e: button.config(bg=color))

        return button

    def make_panel(self, parent, title):

        panel = tk.Frame(parent, bg=PANEL, padx=14, pady=10)
        panel.pack(fill="x", pady=5)

        tk.Label(
            panel,
            text=title,
            font=(self.font, 10, "bold"),
            bg=PANEL,
            fg=MUTED
        ).pack(anchor="w", pady=(0, 4))

        return panel

    def make_info_label(self, parent, variable, bold=False):

        tk.Label(
            parent,
            textvariable=variable,
            bg=PANEL,
            fg=TEXT,
            font=(self.font, 10, "bold" if bold else "normal"),
            anchor="w",
            justify="left",
            wraplength=380
        ).pack(fill="x", pady=2)

    # -----------------------------------------------------------------------
    # Board display
    # -----------------------------------------------------------------------

    def render_board(
        self,
        active_cell=None,
        assigned_cell=None,
        neighbor_cell=None
    ):

        canvas = self.canvas
        canvas.delete("all")

        for r in range(9):
            for c in range(9):

                value = self.board[r][c]

                source = self.assigned_source.get((r, c))
                is_given = (
                    self.initial_board is not None
                    and self.initial_board[r][c] != 0
                )

                if active_cell == (r, c):
                    bg, fg = HIGHLIGHT, ACCENT

                elif neighbor_cell == (r, c):
                    bg, fg = NEIGHBOR, WARNING

                elif assigned_cell == (r, c):
                    bg, fg = ASSIGNED, SUCCESS

                elif source == "AC-3":
                    bg, fg = ASSIGNED, SUCCESS

                elif source == "Backtracking":
                    bg, fg = BACKTRACK, WARNING

                elif is_given:
                    bg, fg = GIVEN, TEXT

                else:
                    bg, fg = PANEL, TEXT

                x0 = PAD + c * CELL
                y0 = PAD + r * CELL

                canvas.create_rectangle(
                    x0, y0, x0 + CELL, y0 + CELL,
                    fill=bg,
                    outline=""
                )

                if value:
                    canvas.create_text(
                        x0 + CELL / 2,
                        y0 + CELL / 2,
                        text=str(value),
                        fill=fg,
                        font=(
                            self.font,
                            21,
                            "bold" if is_given else "normal"
                        )
                    )

        for i in range(10):

            thick = i % 3 == 0

            colour = LINE_THICK if thick else LINE_THIN
            width = 3 if thick else 1

            pos = PAD + i * CELL

            canvas.create_line(
                PAD, pos, PAD + 9 * CELL, pos, fill=colour, width=width
            )
            canvas.create_line(
                pos, PAD, pos, PAD + 9 * CELL, fill=colour, width=width
            )

    def rebuild_board(self, upto):
        """Recreate the board as it looks after the first `upto` steps."""

        self.board = [row.copy() for row in self.initial_board]
        self.assigned_source = {}

        for visual_step in self.steps[:upto]:

            if visual_step["kind"] == "assignment":

                r, c = visual_step["assignment"]["cell"]

                self.board[r][c] = visual_step["assignment"]["value"]
                self.assigned_source[(r, c)] = visual_step["source"]

    def update_progress(self):

        total = len(self.steps)

        self.progress_var.set(f"Step: {self.step_index} / {total}")

        self.progress_bar.config(
            maximum=max(total, 1),
            value=self.step_index
        )

    def clear_info(self):

        self.arc_var.set("Arc: -")
        self.removed_var.set("Removed values: -")
        self.domain_var.set("Domain after revision: -")
        self.queue_var.set("Queue size: -")

    # -----------------------------------------------------------------------
    # Generate and solve
    # -----------------------------------------------------------------------

    def set_busy(self, busy):

        self.busy = busy

        self.generate_button.config(
            state="disabled" if busy else "normal",
            text="Working..." if busy else "Generate & Solve"
        )

    def generate_and_solve(self):

        if self.busy:
            return

        self.pause()

        difficulty = self.difficulty.get()

        self.status_var.set(
            f"Generating a {difficulty} puzzle and solving it..."
        )

        self.set_busy(True)

        result = {}

        def work():
            try:
                # Contract: generate_puzzle(difficulty) -> board
                generated_board = generate_puzzle(difficulty)

                # Contract: solve_with_ac(board) -> (solved_board, trace)
                solved_board, trace = solve_with_ac(
                    [row.copy() for row in generated_board]
                )

                result["value"] = (generated_board, solved_board, trace)

            except Exception as exc:
                result["error"] = exc

        thread = threading.Thread(target=work, daemon=True)
        thread.start()

        self.poll_worker(thread, result, difficulty)

    def poll_worker(self, thread, result, difficulty):

        try:
            if not self.root.winfo_exists():
                return
        except tk.TclError:
            return

        if thread.is_alive():
            self.root.after(
                40, self.poll_worker, thread, result, difficulty
            )
            return

        self.set_busy(False)

        if "error" in result:
            self.status_var.set("Generation failed.")
            messagebox.showerror(
                "Generation Error",
                str(result["error"])
            )
            return

        generated_board, solved_board, trace = result["value"]

        if solved_board is None:
            self.status_var.set("The generated puzzle could not be solved.")
            messagebox.showerror(
                "Solver Error",
                "The generated puzzle could not be solved."
            )
            return

        self.load_result(difficulty, generated_board, solved_board, trace)

    def load_result(self, difficulty, generated_board, solved_board, trace):

        self.initial_board = [row.copy() for row in generated_board]
        self.board = [row.copy() for row in generated_board]
        self.assigned_source = {}

        self.solution = solved_board
        self.trace = trace

        self.ac_count = 0
        self.bt_count = 0

        for event in trace:
            if event.get("type") == "ac_assignments":
                self.ac_count += len(event["assignments"])
            elif event.get("type") == "fallback_assignments":
                self.bt_count += len(event["assignments"])

        self.steps = self.build_visual_steps(trace)
        self.step_index = 0
        self.logged_end = False

        self.log_banner("SUDOKU SOLVING TRACE")

        self.clear_info()
        self.update_progress()

        self.status_var.set(
            f"{difficulty.capitalize()} puzzle generated. Ready."
        )

        self.render_board()

    # -----------------------------------------------------------------------
    # Convert solver trace into GUI steps
    # -----------------------------------------------------------------------

    def build_visual_steps(self, trace):

        visual_steps = []

        for event in trace:

            # AC-3 revision event
            if "round" in event and "arc" in event:

                # Most revisions remove nothing; skipping them keeps the
                # animation short and shows only the meaningful steps.
                if self.only_removals.get() and \
                        not event["recently removed"]:
                    continue

                visual_steps.append({
                    "kind": "arc",
                    "event": event
                })

            elif event.get("type") == "ac_assignments":

                for assignment in event["assignments"]:
                    visual_steps.append({
                        "kind": "assignment",
                        "source": "AC-3",
                        "assignment": assignment
                    })

            elif event.get("type") == "fallback_assignments":

                for assignment in event["assignments"]:
                    visual_steps.append({
                        "kind": "assignment",
                        "source": "Backtracking",
                        "assignment": assignment
                    })

            else:
                visual_steps.append({
                    "kind": "status",
                    "event": event
                })

        return visual_steps

    def on_filter_changed(self):

        if not self.trace:
            return

        self.pause()

        self.steps = self.build_visual_steps(self.trace)

        self.reset_animation()

    # -----------------------------------------------------------------------
    # Process one visual step
    # -----------------------------------------------------------------------

    # -----------------------------------------------------------------------
    # Terminal trace (same output format as trace.py)
    # -----------------------------------------------------------------------

    def log_banner(self, title):

        if not TERMINAL_TRACE:
            return

        print("=" * 50)
        print(f"             {title}")
        print("=" * 50)
        sys.stdout.flush()

    def log_step(self, visual_step):

        if not TERMINAL_TRACE:
            return

        kind = visual_step["kind"]

        if kind == "arc":
            print_ac3_event(visual_step["event"])

        elif kind == "status":
            print_solver_event(visual_step["event"])

        else:
            item = visual_step["assignment"]

            print(f"\n[{visual_step['source'].upper()} ASSIGNMENT]")
            print(f"{format_cell(item['cell'])} = {item['value']}")

        sys.stdout.flush()

    def show_step(self, visual_step):
        """Display one step (does not change the step counter)."""

        kind = visual_step["kind"]

        if kind == "arc":
            self.process_arc_event(visual_step["event"])

        elif kind == "assignment":
            self.process_assignment(visual_step)

        elif kind == "status":
            self.process_status_event(visual_step["event"])

    def step(self):

        if not self.steps:
            self.status_var.set("Generate a puzzle first.")
            return

        if self.step_index >= len(self.steps):
            self.pause()
            self.show_completed()
            return

        visual_step = self.steps[self.step_index]

        self.show_step(visual_step)
        self.log_step(visual_step)

        self.step_index += 1

        self.update_progress()

        if self.step_index >= len(self.steps):
            self.pause()
            self.show_completed()

    def step_back(self):

        if not self.steps or self.step_index == 0:
            return

        self.pause()

        self.step_index -= 1

        self.rebuild_board(self.step_index)

        self.update_progress()

        if self.step_index == 0:
            self.clear_info()
            self.status_var.set("Animation reset.")
            self.render_board()
            return

        # Redisplay the step that is now the "current" one, but make sure
        # its assignment (if any) is not applied twice.
        previous = self.steps[self.step_index - 1]

        self.show_step(previous)

    def finish(self):

        if not self.steps:
            self.status_var.set("Generate a puzzle first.")
            return

        self.pause()

        for visual_step in self.steps[self.step_index:]:
            self.log_step(visual_step)

        self.step_index = len(self.steps)

        self.rebuild_board(self.step_index)

        self.clear_info()
        self.update_progress()

        self.show_completed()

        self.render_board()

    def show_completed(self):

        if not self.logged_end:
            self.logged_end = True
            self.log_banner("END OF TRACE")

        self.status_var.set(
            "Animation completed. "
            f"AC-3 assigned {self.ac_count} cells, "
            f"Backtracking assigned {self.bt_count} cells."
        )

    def process_arc_event(self, event):

        xi, xj = event["arc"]
        r, c = xi

        self.arc_var.set(
            f"AC-3 Revision #{event['round']}: "
            f"R{xi[0] + 1}C{xi[1] + 1} -> "
            f"R{xj[0] + 1}C{xj[1] + 1}"
        )

        removed = event["recently removed"]

        self.removed_var.set(
            f"Removed values: {removed if removed else 'None'}"
        )

        domain = sorted(event["domain_after"])

        self.domain_var.set(
            f"Domain after revision: {domain}"
        )

        self.queue_var.set(
            f"Queue size: {len(event['full queue'])} arcs"
        )

        self.status_var.set(
            f"Revising cell R{r + 1}C{c + 1} against R{xj[0] + 1}C{xj[1] + 1}"
        )

        self.render_board(active_cell=xi, neighbor_cell=xj)

    def process_assignment(self, visual_step):

        assignment = visual_step["assignment"]

        r, c = assignment["cell"]
        value = assignment["value"]

        self.board[r][c] = value
        self.assigned_source[(r, c)] = visual_step["source"]

        self.arc_var.set(
            f"Assignment source: {visual_step['source']}"
        )

        self.removed_var.set("Removed values: -")
        self.domain_var.set(
            f"Assigned R{r + 1}C{c + 1} = {value}"
        )
        self.queue_var.set("Queue size: -")

        self.status_var.set(
            f"{visual_step['source']} assigned a value."
        )

        self.render_board(assigned_cell=(r, c))

    def process_status_event(self, event):

        event_type = event.get("type", "Unknown event")

        if event_type == "csp_built":
            self.status_var.set(
                f"CSP created: {event['variables']} variables, "
                f"{event['arcs']} directed arcs."
            )

        elif event_type == "ac3_finished":
            self.status_var.set(
                f"AC-3 finished. Consistent: {event['consistent']}"
            )

        elif event_type == "fallback_started":
            self.status_var.set(
                "AC-3 could not solve all cells. "
                "Backtracking fallback started."
            )

        elif event_type == "solved_by_ac3":
            self.status_var.set("Puzzle solved by AC-3.")

        elif event_type == "solved_by_backtracking":
            self.status_var.set(
                "Puzzle solved using Backtracking."
            )

        elif event_type == "failure":
            self.status_var.set(
                f"Solving failed: {event.get('reason', '')}"
            )

        self.render_board()

    # -----------------------------------------------------------------------
    # Playback
    # -----------------------------------------------------------------------

    def toggle_play(self):

        if self.playing:
            self.pause()
        else:
            self.play()

    def play(self):

        if not self.steps:
            self.status_var.set("Generate a puzzle first.")
            return

        if self.step_index >= len(self.steps):
            self.status_var.set("Reset the animation to play again.")
            return

        if self.playing:
            return

        self.playing = True
        self.play_button.config(text="Playing...")

        self.schedule_next_step()

    def schedule_next_step(self):

        if not self.playing:
            return

        delay = self.speed.get()

        self.after_id = self.root.after(
            delay,
            self.play_next_step
        )

    def play_next_step(self):

        if not self.playing:
            return

        self.step()

        if self.playing and self.step_index < len(self.steps):
            self.schedule_next_step()
        else:
            self.pause()

    def pause(self):

        self.playing = False

        try:
            self.play_button.config(text="Play")

            if self.after_id is not None:
                self.root.after_cancel(self.after_id)

        except tk.TclError:
            # The window was already destroyed.
            pass

        self.after_id = None

    def reset_animation(self):

        self.pause()

        if self.initial_board is None:
            return

        self.board = [
            row.copy() for row in self.initial_board
        ]

        self.assigned_source = {}
        self.step_index = 0
        self.logged_end = False

        self.clear_info()
        self.status_var.set("Animation reset.")
        self.update_progress()

        self.render_board()


# ---------------------------------------------------------------------------
# Application entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":

    root = tk.Tk()
    app = SudokuSolveGUI(root)
    root.mainloop()