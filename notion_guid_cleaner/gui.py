"""Graphical interface for notion-guid-cleaner."""

import threading
import tkinter as tk
from tkinter import filedialog, ttk
from pathlib import Path

from .cleaner import process_directory
from . import __version__


class GUIApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(f"Notion GUID Cleaner  {__version__}")
        self.root.resizable(True, True)
        self._build_ui()

    def _build_ui(self):
        root = self.root
        root.columnconfigure(0, weight=1)
        root.rowconfigure(3, weight=1)

        # ── Directory row ──────────────────────────────────────────────────
        dir_frame = ttk.Frame(root, padding=(12, 12, 12, 0))
        dir_frame.grid(row=0, column=0, sticky="ew")
        dir_frame.columnconfigure(1, weight=1)

        ttk.Label(dir_frame, text="Directory:").grid(row=0, column=0, sticky="w", padx=(0, 6))
        self.dir_var = tk.StringVar(value=str(Path.cwd()))
        ttk.Entry(dir_frame, textvariable=self.dir_var).grid(row=0, column=1, sticky="ew")
        ttk.Button(dir_frame, text="Browse…", command=self._browse).grid(row=0, column=2, padx=(6, 0))

        # ── Options ────────────────────────────────────────────────────────
        opt_frame = ttk.Frame(root, padding=(12, 8, 12, 4))
        opt_frame.grid(row=1, column=0, sticky="ew")

        self.recursive_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            opt_frame, text="Recursive  (include subdirectories)",
            variable=self.recursive_var,
        ).pack(anchor="w")

        self.dry_run_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            opt_frame, text="Dry-run  (preview only — no files will be changed)",
            variable=self.dry_run_var,
        ).pack(anchor="w", pady=(6, 0))

        # ── Run button ─────────────────────────────────────────────────────
        btn_frame = ttk.Frame(root, padding=(12, 8, 12, 8))
        btn_frame.grid(row=2, column=0, sticky="ew")
        btn_frame.columnconfigure(0, weight=1)

        self.run_btn = ttk.Button(btn_frame, text="Run", command=self._run, width=20)
        self.run_btn.grid(row=0, column=0)

        # ── Output area ────────────────────────────────────────────────────
        out_frame = ttk.LabelFrame(root, text="Output", padding=(8, 4))
        out_frame.grid(row=3, column=0, sticky="nsew", padx=12, pady=(0, 12))
        out_frame.columnconfigure(0, weight=1)
        out_frame.rowconfigure(0, weight=1)

        self.output = tk.Text(
            out_frame,
            wrap="word",
            height=14,
            state="disabled",
            font=("Courier", 11),
            bg="#1e1e1e",
            fg="#d4d4d4",
            insertbackground="white",
            relief="flat",
            borderwidth=0,
        )
        self.output.grid(row=0, column=0, sticky="nsew")

        sb = ttk.Scrollbar(out_frame, orient="vertical", command=self.output.yview)
        sb.grid(row=0, column=1, sticky="ns")
        self.output.configure(yscrollcommand=sb.set)

        # Colour tags for output
        self.output.tag_configure("green",  foreground="#4ec994")
        self.output.tag_configure("yellow", foreground="#e5c07b")
        self.output.tag_configure("red",    foreground="#e06c75")
        self.output.tag_configure("cyan",   foreground="#56b6c2")
        self.output.tag_configure("dim",    foreground="#888888")
        self.output.tag_configure("bold",   font=("Courier", 11, "bold"))

        root.update_idletasks()
        root.minsize(520, 440)

    # ── Internal helpers ───────────────────────────────────────────────────

    def _browse(self):
        path = filedialog.askdirectory(initialdir=self.dir_var.get() or str(Path.cwd()))
        if path:
            self.dir_var.set(path)

    def _write(self, text: str, *tags: str):
        """Append text to the output widget (thread-safe when called via root.after)."""
        self.output.configure(state="normal")
        self.output.insert("end", text, tags if tags else ())
        self.output.configure(state="disabled")
        self.output.see("end")

    def _clear_output(self):
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.configure(state="disabled")

    # ── Run logic ──────────────────────────────────────────────────────────

    def _run(self):
        directory = Path(self.dir_var.get()).resolve()
        self._clear_output()

        if not directory.is_dir():
            self._write(f"✗ Not a valid directory: {directory}\n", "red")
            return

        recursive = self.recursive_var.get()
        dry_run = self.dry_run_var.get()

        self.run_btn.configure(state="disabled")

        # Print header
        self._write("notion-guid-cleaner  ", "cyan", "bold")
        self._write(f"{__version__}\n", "dim")
        self._write(f"  Directory : {directory}\n")
        self._write(f"  Recursive : {'yes' if recursive else 'no'}\n")
        self._write("  Mode      : ")
        if dry_run:
            self._write("DRY-RUN  (preview only)\n\n", "yellow")
        else:
            self._write("LIVE  (renaming files)\n\n", "green")

        def worker():
            summary = process_directory(directory, recursive=recursive, dry_run=dry_run)
            self.root.after(0, lambda: self._display_results(summary, directory, dry_run))

        threading.Thread(target=worker, daemon=True).start()

    def _display_results(self, summary, directory: Path, dry_run: bool):
        def rel(path: Path) -> Path:
            try:
                return path.relative_to(directory)
            except ValueError:
                return path

        if dry_run:
            items = summary.pending
            if not items:
                self._write("  No files with Notion GUIDs found.\n", "dim")
            for r in items:
                self._write("  ~  ", "yellow")
                self._write(f"{rel(r.old_path.parent) / r.old_path.name}", "dim")
                self._write("\n     → ")
                self._write(f"{r.new_path.name}\n", "green")
        else:
            for r in summary.renamed:
                self._write("  ✓  ", "green")
                self._write(f"{rel(r.old_path)}  →  ")
                self._write(f"{r.new_path.name}\n", "green")

            for r in summary.conflicts:
                self._write(f"  !  {rel(r.old_path)}  (conflict — target exists)\n", "yellow")

            for r in summary.errors:
                self._write(f"  ✗  {rel(r.old_path)}  {r.error or ''}\n", "red")

        # Summary line
        self._write("\n")
        if dry_run:
            n = len(summary.pending)
            self._write(f"  {n} file(s) would be renamed.\n", "bold")
            if n:
                self._write("  Uncheck 'Dry-run' and click Run to apply changes.\n", "yellow")
        else:
            self._write(f"  Renamed: {len(summary.renamed)}", "green", "bold")
            if summary.conflicts:
                self._write(f"   Conflicts: {len(summary.conflicts)}", "yellow")
            if summary.errors:
                self._write(f"   Errors: {len(summary.errors)}", "red")
            self._write("\n")

        self.run_btn.configure(state="normal")


def launch_gui():
    """Open the graphical interface."""
    root = tk.Tk()
    GUIApp(root)
    root.mainloop()
