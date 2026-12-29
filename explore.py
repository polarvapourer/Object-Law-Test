# @Author: Ibrahim Bashir
# @Date: 29 December 2026
# @Version: 1.1.0
# explore.py - the second window: compare orbit shapes, noise levels and sampling.

# threading runs the sums in the background; queue carries messages back.
import queue
import threading

# tkinter and ttk draw the window.
import tkinter as tk
from tkinter import ttk

# Our own files.
import fit
import sweep

# Short column titles for the three choices of what a law may adjust.
COLUMNS = ["Nothing adjusted", "Start adjusted", "Start and strength adjusted"]


# Check what the user typed. Upper limits stop a run that would take hours.
def read_settings(eccentricity, noise, samples, orbits, trials):
    try:
        settings = {"eccentricity": float(eccentricity), "noise": float(noise),
                    "samples": int(samples)}
        orbits, trials = int(orbits), int(trials)
    except ValueError:
        raise ValueError("Please type numbers. Positions, orbits and trials are whole numbers.")
    if not 0.0 <= settings["eccentricity"] <= 0.6:
        raise ValueError("Eccentricity must be between 0 and 0.6.")
    if not 0.0001 <= settings["noise"] <= 0.5:
        raise ValueError("Noise must be between 0.0001 and 0.5.")
    if not 5 <= settings["samples"] <= 80:
        raise ValueError("Positions per orbit must be between 5 and 80.")
    if not 1 <= orbits <= 20:
        raise ValueError("Orbits must be between 1 and 20.")
    if not 1 <= trials <= 9:
        raise ValueError("Trials must be between 1 and 9.")
    return settings, orbits, trials


# The explorer is an extra window on top of the main one.
class Explorer(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.messages = queue.Queue()
        self.title("What makes the two laws easier to tell apart?")
        self.geometry("760x480")
        self.minsize(700, 420)
        frame = ttk.Frame(self, padding=12)
        frame.pack(fill="both", expand=True)

        # The list that chooses which setting to vary.
        self.choice = tk.StringVar(value=list(sweep.SWEEPS)[0])
        ttk.Label(frame, text="Vary").grid(row=0, column=0, sticky="w", pady=3)
        ttk.Combobox(frame, textvariable=self.choice, values=list(sweep.SWEEPS),
                     state="readonly", width=32).grid(row=0, column=1, sticky="w")

        # One labelled box for each setting that stays fixed.
        rows = [("Eccentricity (0 to 0.6)", "0.19"), ("Noise", "0.03"),
                ("Positions per orbit", "40"), ("Orbits of data (1 to 20)", "8"),
                ("Trials (1 to 9)", "3")]
        self.boxes = []
        for row, (text, value) in enumerate(rows, start=1):
            box = tk.StringVar(value=value)
            self.boxes.append(box)
            ttk.Label(frame, text=text).grid(row=row, column=0, sticky="w", pady=3)
            ttk.Entry(frame, textvariable=box, width=10).grid(row=row, column=1, sticky="w")

        # The run button, a status line and the results table.
        self.button = ttk.Button(frame, text="Compare", command=self.start)
        self.button.grid(row=6, column=0, sticky="w", pady=8)
        self.status = ttk.Label(frame, text="A score above 9 means p = 2 is clearly preferred.")
        self.status.grid(row=6, column=1, sticky="w")
        self.table = ttk.Treeview(frame, columns=["value"] + COLUMNS, show="headings", height=7)
        for column, heading in zip(["value"] + COLUMNS, ["Value"] + COLUMNS):
            self.table.heading(column, text=heading)
            self.table.column(column, anchor="center", width=80 if column == "value" else 200)
        self.table.grid(row=7, column=0, columnspan=2, sticky="nsew")
        # Let the table grow when the window grows.
        frame.rowconfigure(7, weight=1)
        frame.columnconfigure(1, weight=1)

    # Called when Compare is pressed.
    def start(self):
        try:
            settings, orbits, trials = read_settings(*[box.get() for box in self.boxes])
        except ValueError as problem:
            self.status.config(text=str(problem))
            return
        self.button.config(state="disabled")
        self.table.delete(*self.table.get_children())
        self.status.config(text="Working...")
        threading.Thread(target=self.work, daemon=True,
                         args=(self.choice.get(), settings, orbits, trials)).start()
        self.after(100, self.check_messages)

    # Runs in the background and only posts messages.
    def work(self, name, settings, orbits, trials):
        def progress(text):
            self.messages.put(("status", text))
        try:
            self.messages.put(("done", sweep.run_sweep(name, settings, orbits, trials, progress)))
        except Exception as problem:  # show any surprise in the window
            self.messages.put(("error", f"Something went wrong: {problem}"))

    # Runs in the window and updates the screen.
    def check_messages(self):
        while not self.messages.empty():
            kind, value = self.messages.get()
            if kind == "status":
                self.status.config(text=value)
                continue
            self.button.config(state="normal")
            if kind == "done":
                for setting, scores in value:
                    # Show tiny negative numbers as 0.0 rather than -0.0.
                    self.table.insert("", "end", values=[setting] + [
                        f"{round(score, 1) + 0.0:.1f}" for score in scores])
                self.status.config(text="Finished. Above 9 means p = 2 is clearly preferred.")
            else:
                self.status.config(text=value)
            return
        self.after(100, self.check_messages)
