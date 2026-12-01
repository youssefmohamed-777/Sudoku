# =============================================================================
# FILE: main.py
# OWNER: Person B
# PURPOSE: Application shell - Main menu for both Sudoku GUI modes.
# =============================================================================
#
# CONTRACT:
#   Mode 1 -> gui_solve.SudokuSolveGUI
#   Mode 2 -> gui_input.SudokuInputGUI
#
# DESIGN DECISIONS:
#   1. The main menu is the application entry point.
#   2. Each mode runs inside a separate Toplevel window.
#   3. The main menu is hidden while a mode is active.
#   4. Closing a mode returns the user to the main menu.
#   5. Mode 1 difficulty is selected from the main menu and passed
#      to the SudokuSolveGUI instance.
#   6. The application uses one Tk() root and one mainloop().
# =============================================================================

import tkinter as tk
from tkinter import messagebox

from gui_solve import SudokuSolveGUI
from gui_input import SudokuInputGUI


# ---------------------------------------------------------------------------
# COLORS
# ---------------------------------------------------------------------------

BG = "#F3F5F9"
PANEL = "#FFFFFF"
TEXT = "#202938"
MUTED = "#667085"
ACCENT = "#2563EB"
SUCCESS = "#15803D"
BORDER = "#CBD5E1"


class SudokuApplication:

    def __init__(self, root):

        self.root = root

        self.root.title("Sudoku AI Solver")
        self.root.geometry("600x720")
        self.root.minsize(550, 700)
        self.root.configure(bg=BG)

        self.active_window = None
        self.active_app = None

        self.difficulty = tk.StringVar(value="easy")

        self.build_menu()

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.exit_application
        )

    # -----------------------------------------------------------------------
    # Main menu
    # -----------------------------------------------------------------------

    def build_menu(self):

        # Main container
        container = tk.Frame(
            self.root,
            bg=BG
        )
        container.pack(
            fill="both",
            expand=True,
            padx=35,
            pady=30
        )

        # ---------------- Header ----------------

        tk.Label(
            container,
            text="SUDOKU AI SOLVER",
            font=("Segoe UI", 25, "bold"),
            bg=BG,
            fg=TEXT
        ).pack(pady=(25, 5))

        tk.Label(
            container,
            text="Artificial Intelligence Assignment 2",
            font=("Segoe UI", 11),
            bg=BG,
            fg=MUTED
        ).pack()

        tk.Label(
            container,
            text="Choose a mode to get started",
            font=("Segoe UI", 12),
            bg=BG,
            fg=TEXT
        ).pack(pady=(25, 15))

        # ---------------- Mode 1 panel ----------------

        mode1_panel = tk.LabelFrame(
            container,
            text="Mode 1 - AI Solver",
            font=("Segoe UI", 12, "bold"),
            bg=PANEL,
            fg=TEXT,
            padx=20,
            pady=15,
            bd=1,
            relief="solid"
        )

        mode1_panel.pack(fill="x", pady=10)

        tk.Label(
            mode1_panel,
            text=(
                "Generate a Sudoku puzzle and watch the AI solve it "
                "using AC-3 and Backtracking."
            ),
            font=("Segoe UI", 10),
            bg=PANEL,
            fg=MUTED,
            wraplength=450,
            justify="left"
        ).pack(anchor="w", pady=(0, 12))

        tk.Label(
            mode1_panel,
            text="Select difficulty:",
            font=("Segoe UI", 10),
            bg=PANEL,
            fg=TEXT
        ).pack(anchor="w")

        difficulty_box = tk.OptionMenu(
            mode1_panel,
            self.difficulty,
            "easy",
            "intermediate",
            "hard"
        )

        difficulty_box.config(
            font=("Segoe UI", 10),
            bg="#E2E8F0",
            fg=TEXT,
            relief="flat",
            width=18
        )

        difficulty_box.pack(anchor="w", pady=7)

        tk.Button(
            mode1_panel,
            text="Launch Mode 1",
            command=self.open_mode1,
            font=("Segoe UI", 11, "bold"),
            bg=ACCENT,
            fg="white",
            activebackground="#1D4ED8",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            padx=20,
            pady=9
        ).pack(fill="x", pady=(8, 0))

        # ---------------- Mode 2 panel ----------------

        mode2_panel = tk.LabelFrame(
            container,
            text="Mode 2 - User Input",
            font=("Segoe UI", 12, "bold"),
            bg=PANEL,
            fg=TEXT,
            padx=20,
            pady=15,
            bd=1,
            relief="solid"
        )

        mode2_panel.pack(fill="x", pady=10)

        tk.Label(
            mode2_panel,
            text=(
                "Enter your own Sudoku puzzle, validate it, "
                "and let the AI find a solution."
            ),
            font=("Segoe UI", 10),
            bg=PANEL,
            fg=MUTED,
            wraplength=450,
            justify="left"
        ).pack(anchor="w", pady=(0, 12))

        tk.Button(
            mode2_panel,
            text="Launch Mode 2",
            command=self.open_mode2,
            font=("Segoe UI", 11, "bold"),
            bg=SUCCESS,
            fg="white",
            activebackground="#166534",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            padx=20,
            pady=9
        ).pack(fill="x")

        # ---------------- Footer ----------------

        tk.Label(
            container,
            text="Sudoku CSP | AC-3 | Backtracking",
            font=("Segoe UI", 9),
            bg=BG,
            fg=MUTED
        ).pack(side="bottom", pady=10)

    # -----------------------------------------------------------------------
    # Open Mode 1
    # -----------------------------------------------------------------------

    def open_mode1(self):

        if self.active_window is not None:
            return

        try:

            # Hide main menu.
            self.root.withdraw()

            # Create a separate window for Mode 1.
            window = tk.Toplevel(self.root)

            self.active_window = window

            # Create Mode 1 application.
            app = SudokuSolveGUI(window)

            # Pass the selected difficulty from the main menu.
            app.difficulty.set(self.difficulty.get())

            self.active_app = app

            # Handle closing the mode window.
            window.protocol(
                "WM_DELETE_WINDOW",
                self.close_active_mode
            )

        except Exception as exc:

            self.restore_menu()

            messagebox.showerror(
                "Mode 1 Error",
                f"Could not launch Mode 1:\n{exc}"
            )

    # -----------------------------------------------------------------------
    # Open Mode 2
    # -----------------------------------------------------------------------

    def open_mode2(self):

        if self.active_window is not None:
            return

        try:

            # Hide main menu.
            self.root.withdraw()

            # Create a separate window for Mode 2.
            window = tk.Toplevel(self.root)

            self.active_window = window

            # Create Mode 2 application.
            app = SudokuInputGUI(window)

            self.active_app = app

            # Handle closing the mode window.
            window.protocol(
                "WM_DELETE_WINDOW",
                self.close_active_mode
            )

        except Exception as exc:

            self.restore_menu()

            messagebox.showerror(
                "Mode 2 Error",
                f"Could not launch Mode 2:\n{exc}"
            )

    # -----------------------------------------------------------------------
    # Close active mode and return to menu
    # -----------------------------------------------------------------------

    def close_active_mode(self):

        if self.active_app is not None:

            # Stop Mode 1 animation if it is running.
            if hasattr(self.active_app, "pause"):
                self.active_app.pause()

        if self.active_window is not None:

            try:
                self.active_window.destroy()
            except tk.TclError:
                pass

        self.active_window = None
        self.active_app = None

        self.restore_menu()

    # -----------------------------------------------------------------------
    # Restore main menu
    # -----------------------------------------------------------------------

    def restore_menu(self):

        self.active_window = None
        self.active_app = None

        try:
            self.root.deiconify()
            self.root.lift()
        except tk.TclError:
            pass

    # -----------------------------------------------------------------------
    # Exit application
    # -----------------------------------------------------------------------

    def exit_application(self):

        if self.active_app is not None:

            if hasattr(self.active_app, "pause"):
                self.active_app.pause()

        self.active_app = None
        self.active_window = None

        self.root.destroy()


# ---------------------------------------------------------------------------
# Application entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":

    root = tk.Tk()

    app = SudokuApplication(root)

    root.mainloop()