"""Core logic for removing Notion GUIDs from filenames."""

import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Tuple

# Notion exports append a 32-character hex GUID before the extension
# Example: "My Page 1a2b3c4d5e6f7890abcdef1234567890.md"
GUID_PATTERN = re.compile(r'\s+[0-9a-f]{32}$', re.IGNORECASE)


@dataclass
class RenameResult:
    """Represents the outcome of a single rename operation."""
    old_path: Path
    new_path: Path
    status: str  # "renamed", "skipped", "conflict", "error"
    error: Optional[str] = None

    @property
    def changed(self) -> bool:
        return self.old_path != self.new_path


@dataclass
class Summary:
    """Aggregated results from a rename run."""
    results: List[RenameResult] = field(default_factory=list)

    @property
    def renamed(self) -> List[RenameResult]:
        return [r for r in self.results if r.status == "renamed"]

    @property
    def skipped(self) -> List[RenameResult]:
        return [r for r in self.results if r.status == "skipped"]

    @property
    def conflicts(self) -> List[RenameResult]:
        return [r for r in self.results if r.status == "conflict"]

    @property
    def errors(self) -> List[RenameResult]:
        return [r for r in self.results if r.status == "error"]

    @property
    def pending(self) -> List[RenameResult]:
        """Files that would be renamed (used in dry-run mode)."""
        return [r for r in self.results if r.status == "pending"]


def clean_filename(filename: str) -> str:
    """Return a new filename with Notion's GUID suffix removed.

    Args:
        filename: The original filename (basename only, not a full path).

    Returns:
        The cleaned filename, or the original if no GUID was found.
    """
    stem, ext = os.path.splitext(filename)
    cleaned_stem = GUID_PATTERN.sub('', stem)
    return cleaned_stem + ext


def collect_files(directory: Path, recursive: bool = False) -> List[Path]:
    """Collect all files to be processed.

    Args:
        directory: Root directory to scan.
        recursive: Whether to descend into subdirectories.

    Returns:
        A list of file paths.
    """
    if recursive:
        return [p for p in directory.rglob('*') if p.is_file()]
    return [p for p in directory.iterdir() if p.is_file()]


def plan_renames(files: List[Path]) -> List[Tuple[Path, Path]]:
    """Build a list of (old_path, new_path) pairs for files that need renaming.

    Args:
        files: List of file paths to inspect.

    Returns:
        List of (old, new) path tuples where the name would change.
    """
    pairs = []
    for old in files:
        new_name = clean_filename(old.name)
        if new_name != old.name:
            new_path = old.parent / new_name
            pairs.append((old, new_path))
    return pairs


def process_directory(
    directory: Path,
    recursive: bool = False,
    dry_run: bool = True,
) -> Summary:
    """Scan a directory and rename (or preview renaming) files with GUID suffixes.

    Args:
        directory: Directory to process.
        recursive: Descend into subdirectories.
        dry_run: If True, no files are actually renamed.

    Returns:
        A Summary of all rename operations.
    """
    summary = Summary()
    files = collect_files(directory, recursive=recursive)
    pairs = plan_renames(files)

    # Files with no GUID — record as skipped only when explicitly needed by caller
    # (omitted here to keep summary lean; callers can compute from total - pending)

    for old_path, new_path in pairs:
        if dry_run:
            result = RenameResult(old_path=old_path, new_path=new_path, status="pending")
        else:
            if new_path.exists():
                result = RenameResult(
                    old_path=old_path,
                    new_path=new_path,
                    status="conflict",
                    error=f"Target already exists: {new_path}",
                )
            else:
                try:
                    old_path.rename(new_path)
                    result = RenameResult(old_path=old_path, new_path=new_path, status="renamed")
                except OSError as exc:
                    result = RenameResult(
                        old_path=old_path,
                        new_path=new_path,
                        status="error",
                        error=str(exc),
                    )

        summary.results.append(result)

    return summary
