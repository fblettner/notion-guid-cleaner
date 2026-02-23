"""Command-line interface for notion-guid-cleaner."""

import argparse
import sys
from pathlib import Path

from .cleaner import process_directory
from . import __version__

# ── ANSI colours (no external deps) ────────────────────────────────────────────
RESET  = "\033[0m"
BOLD   = "\033[1m"
GREEN  = "\033[32m"
YELLOW = "\033[33m"
RED    = "\033[31m"
CYAN   = "\033[36m"
DIM    = "\033[2m"


def _supports_color() -> bool:
    """Return True if the terminal supports ANSI colour codes."""
    import os
    return hasattr(sys.stdout, "isatty") and sys.stdout.isatty() and os.name != "nt"


def c(text: str, *codes: str) -> str:
    """Wrap text in ANSI codes if colour is supported."""
    if not _supports_color():
        return text
    return "".join(codes) + text + RESET


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="notion-guid-cleaner",
        description=(
            "Remove Notion GUID suffixes from exported filenames.\n\n"
            "Notion appends a 32-character hex ID to every file when exporting a\n"
            "database (e.g. 'My Page 1a2b3c4d5e6f7890abcdef1234567890.md').\n"
            "This tool strips those IDs and restores clean filenames."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  notion-guid-cleaner                        # dry-run in current directory\n"
            "  notion-guid-cleaner ./export               # dry-run in ./export\n"
            "  notion-guid-cleaner ./export -r            # dry-run, recursive\n"
            "  notion-guid-cleaner ./export -r --run      # rename files for real\n"
            "  notion-guid-cleaner ./export --run -v      # rename + show unchanged files\n"
        ),
    )

    parser.add_argument(
        "directory",
        nargs="?",
        default=".",
        metavar="DIRECTORY",
        help="Directory to process (default: current directory)",
    )
    parser.add_argument(
        "-r", "--recursive",
        action="store_true",
        help="Recurse into subdirectories",
    )
    parser.add_argument(
        "--run",
        action="store_true",
        help="Actually rename files (default: dry-run, no changes made)",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Show files that were not changed",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    return parser


def main(argv=None):
    # Launch GUI when invoked with no arguments from the terminal
    if argv is None and len(sys.argv) == 1:
        try:
            from .gui import launch_gui
            launch_gui()
            return
        except Exception:
            pass  # tkinter unavailable — fall through to CLI (shows help)

    parser = build_parser()
    args = parser.parse_args(argv)

    directory = Path(args.directory).resolve()
    dry_run   = not args.run

    if not directory.is_dir():
        print(c(f"✗ Not a valid directory: {directory}", RED, BOLD), file=sys.stderr)
        sys.exit(1)

    # ── Header ──────────────────────────────────────────────────────────────────
    mode_label = c("DRY-RUN", YELLOW, BOLD) if dry_run else c("LIVE", GREEN, BOLD)
    print(c("notion-guid-cleaner", CYAN, BOLD) + f"  {__version__}")
    print(f"  Directory : {directory}")
    print(f"  Recursive : {'yes' if args.recursive else 'no'}")
    print(f"  Mode      : {mode_label}" + (" — no files will be changed" if dry_run else ""))
    print()

    # ── Process ─────────────────────────────────────────────────────────────────
    summary = process_directory(directory, recursive=args.recursive, dry_run=dry_run)

    # ── Output per file ─────────────────────────────────────────────────────────
    if dry_run:
        items = summary.pending
        if not items:
            print(c("  No files with Notion GUIDs found.", DIM))
        for r in items:
            rel = r.old_path.relative_to(directory)
            print(
                f"  {c('~', YELLOW)}  {rel.parent / c(r.old_path.name, DIM)}\n"
                f"     {c('→', CYAN)}  {r.new_path.name}"
            )
    else:
        for r in summary.renamed:
            rel = r.old_path.relative_to(directory)
            print(f"  {c('✓', GREEN)}  {rel.parent / r.old_path.name}  →  {c(r.new_path.name, GREEN)}")

        for r in summary.conflicts:
            rel = r.old_path.relative_to(directory)
            print(f"  {c('!', YELLOW)}  {rel}  {c('(conflict — target exists)', YELLOW)}")

        for r in summary.errors:
            rel = r.old_path.relative_to(directory)
            print(f"  {c('✗', RED)}  {rel}  {c(r.error or '', RED)}")

    # ── Summary ──────────────────────────────────────────────────────────────────
    print()
    if dry_run:
        pending_count = len(summary.pending)
        print(c(f"  {pending_count} file(s) would be renamed.", BOLD))
        if pending_count:
            print(c("  Run with --run to apply changes.", YELLOW))
    else:
        print(
            c(f"  Renamed : {len(summary.renamed)}", GREEN) + "   "
            + (c(f"Conflicts: {len(summary.conflicts)}", YELLOW) if summary.conflicts else "")
            + "   "
            + (c(f"Errors: {len(summary.errors)}", RED) if summary.errors else "")
        )

    # Exit with non-zero code if there were errors
    if summary.errors:
        sys.exit(2)


if __name__ == "__main__":
    main()
