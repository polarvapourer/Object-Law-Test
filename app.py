# @Author: Ibrahim Bashir
# @Date: 28 December 2026
# @Version: 1.0.0
# app.py - the window you see. Run this file to start the program.

# threading lets the sums run in the background so the window does not freeze.
import threading

# queue is a safe "letterbox" for passing messages from the background to the window.
import queue

# sys and Path help us find the icon file, both normally and inside the .exe.
import sys
from pathlib import Path

# tkinter is Python's built-in toolkit for windows; ttk gives the modern-looking parts.
import tkinter as tk
from tkinter import ttk

# Our own files.
import explore
import fit

# The largest settings allowed, so a typo cannot start an hours-long run.
MAX_ORBITS = 40
MAX_TRIALS = 20


# Find a file that ships with the program.
def resource(name):
    # A PyInstaller .exe unpacks its files into a temporary folder named sys._MEIPASS.
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))
    return base / name


# Check what the user typed and explain kindly if it is wrong.
def read_settings(noise_text, orbits_text, trials_text):
    try:
        noise = float(noise_text)
        max_orbits = int(orbits_text)
        trials = int(trials_text)
    except ValueError:
        raise ValueError("Please type numbers. Orbits and trials must be whole numbers.")
    if not 0.0001 <= noise <= 0.5:
        raise ValueError("Noise must be between 0.0001 and 0.5.")
    if not 1 <= max_orbits <= MAX_ORBITS:
        raise ValueError(f"Orbits must be between 1 and {MAX_ORBITS}.")
    if not 1 <= trials <= MAX_TRIALS:
        raise ValueError(f"Trials must be between 1 and {MAX_TRIALS}.")
    return noise, max_orbits, trials


# Everything about the window lives in this class.
class App:
    def __init__(self, root):
        self.root = root
        self.messages = queue.Queue()
        # Title, starting size and smallest allowed size of the window.
        root.title("Which force law? p = 2 against p = 2.02")
        root.geometry("760x620")
        root.minsize(640, 520)
        # Use our icon if the file is there; carry on without it if not.
        try:
            root.iconbitmap(default=str(resource("assets/orbit.ico")))
        except tk.TclError:
            pass
        self.build_controls()
        self.build_results()

    # The top part: three boxes to type in, one list to choose from and a button.
    def build_controls(self):
        frame = ttk.Frame(self.root, padding=12)
        frame.pack(fill="x")

        # The values the boxes start with.
        self.noise = tk.StringVar(value="0.1")
        self.orbits = tk.StringVar(value="15")
        self.trials = tk.StringVar(value="5")
        self.mode = tk.StringVar(value=fit.START_ONLY)

        # One row per setting: a label on the left, a box on the right.
        rows = [
            ("Noise in each position (orbit radius is about 1)", self.noise),
            (f"Longest record, in orbits (1 to {MAX_ORBITS})", self.orbits),
            (f"Repeat with fresh noise, trials (1 to {MAX_TRIALS})", self.trials),
        ]
        for row, (text, variable) in enumerate(rows):
            ttk.Label(frame, text=text).grid(row=row, column=0, sticky="w", pady=3)
            ttk.Entry(frame, textvariable=variable, width=10).grid(row=row, column=1, sticky="w")

        # The drop-down list of what the fit may adjust.
        ttk.Label(frame, text="Each law may adjust").grid(row=3, column=0, sticky="w", pady=3)
        ttk.Combobox(frame, textvariable=self.mode, values=fit.MODES,
                     state="readonly", width=34).grid(row=3, column=1, sticky="w")

        # The button that starts the experiment.
        self.button = ttk.Button(frame, text="Run experiment", command=self.start)
        self.button.grid(row=4, column=0, sticky="w", pady=(8, 0))
        # A second button opens the eccentricity explorer in its own window.
        ttk.Button(frame, text="Explore orbit shape...",
                   command=lambda: explore.Explorer(self.root)).grid(
                       row=4, column=1, sticky="w", pady=(8, 0))

        # A line of friendly status text and the headline answer.
        self.status = ttk.Label(self.root, text="Press Run experiment.", padding=(12, 0))
        self.status.pack(anchor="w")
        self.answer = ttk.Label(self.root, text="", padding=(12, 4),
                                font=("Segoe UI", 12, "bold"), wraplength=720)
        self.answer.pack(anchor="w")

    # The bottom part: a table of numbers.
    def build_results(self):
        frame = ttk.Frame(self.root, padding=12)
        frame.pack(fill="both", expand=True)
        columns = ("orbits", "typical", "weakest", "right")
        headings = ("Orbits of data", "Typical score", "Weakest score", "Trials clearly right")
        self.table = ttk.Treeview(frame, columns=columns, show="headings")
        for column, heading in zip(columns, headings):
            self.table.heading(column, text=heading)
            self.table.column(column, anchor="center", width=140)
        # A scroll bar for long tables.
        bar = ttk.Scrollbar(frame, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=bar.set)
        self.table.pack(side="left", fill="both", expand=True)
        bar.pack(side="right", fill="y")

    # Called when the button is pressed.
    def start(self):
        try:
            noise, max_orbits, trials = read_settings(
                self.noise.get(), self.orbits.get(), self.trials.get())
        except ValueError as problem:
            self.status.config(text=str(problem))
            return
        # Clear the old answer and stop the button being pressed twice.
        self.button.config(state="disabled")
        self.answer.config(text="")
        self.table.delete(*self.table.get_children())
        self.status.config(text="Working...")
        # Do the sums in the background.
        threading.Thread(target=self.work, daemon=True,
                         args=(noise, max_orbits, trials, self.mode.get())).start()
        # Check the letterbox shortly.
        self.root.after(100, self.check_messages)

    # Runs in the background. It must not touch the window, only post messages.
    def work(self, noise, max_orbits, trials, mode):
        try:
            all_scores = []
            for trial in range(trials):
                def progress(orbits):
                    self.messages.put(("status",
                        f"Trial {trial + 1} of {trials}: {orbits} of {max_orbits} orbits"))
                all_scores.append(fit.run_trial(noise, max_orbits, mode, trial, progress))
            self.messages.put(("done", all_scores))
        except Exception as problem:  # show any surprise in the window
            self.messages.put(("error", f"Something went wrong: {problem}"))

    # Runs in the window. Reads the messages and updates the screen.
    def check_messages(self):
        while not self.messages.empty():
            kind, value = self.messages.get()
            if kind == "status":
                self.status.config(text=value)
                continue
            # Both "done" and "error" mean the run is over.
            self.button.config(state="normal")
            if kind == "done":
                self.show(value)
            else:
                self.status.config(text=value)
            return
        self.root.after(100, self.check_messages)

    # Fill the table and write the headline.
    def show(self, all_scores):
        trials = len(all_scores)
        # zip(*...) turns "one list per trial" into "one list per record length".
        for orbits, scores in enumerate(zip(*all_scores), start=1):
            typical = sorted(scores)[trials // 2]
            right = sum(score > fit.CLEAR_MARGIN for score in scores)
            self.table.insert("", "end", values=(
                orbits, f"{typical:.1f}", f"{min(scores):.1f}", f"{right} of {trials}"))
        needed = fit.orbits_needed(all_scores)
        if needed is None:
            text = "Not settled: try a longer record or less noise."
        else:
            text = f"p = 2 is clearly preferred in every trial from {needed} orbit(s) onwards."
        self.answer.config(text=text)
        self.status.config(text="Finished.")


# Start the program only when this file is run directly.
if __name__ == "__main__":
    window = tk.Tk()
    App(window)
    window.mainloop()
