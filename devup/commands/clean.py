"""devup clean -- remove build artefacts and cache directories.

Exported symbol
---------------
clean_command : the Typer callback for ``devup clean [PATH]``
"""
from __future__ import annotations

import shutil
from pathlib import Path
from typing import Sequence, Tuple

from rich.console import Console
from rich.panel import Panel

console = Console()

# ---------------------------------------------------------------------------
# Patterns that are safe to delete.  Each entry is (glob_pattern, kind)
# where kind is "dir" or "file".
# ---------------------------------------------------------------------------
_JUNK_PATTERNS: Sequence[Tuple[str, str]] = [
    ("__pycache__",   "dir"),
    ("*.pyc",         "file"),
    ("*.pyo",         "file"),
    (".pytest_cache", "dir"),
    ("*.egg-info",    "dir"),
    (".mypy_cache",   "dir"),
    (".ruff_cache",   "dir"),
    ("htmlcov",       "dir"),
    (".coverage",     "file"),
    ("*.log",         "file"),
    ("build",         "dir"),
    ("dist",          "dir"),
    (".DS_Store",     "file"),
]


def _format_size(size_bytes: int) -> str:
    """Return a human-readable string for *size_bytes*.

    Args:
        size_bytes: Number of bytes to format.

    Returns:
        A string such as ``"4.2 KB"`` or ``"1.30 MB"``.
    """
    if size_bytes < 1024:
        return f"{size_bytes} B"
    if size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    return f"{size_bytes / (1024 * 1024):.2f} MB"


def clean_command(path: str) -> None:
    """Remove build artefacts and cache directories from *path*.

    Walks the directory tree rooted at *path* and deletes every file or
    folder that matches one of the patterns in ``_JUNK_PATTERNS``.  A
    summary is printed at the end showing how many items were removed and
    how much disk space was freed.

    Args:
        path: Root directory to clean.  Defaults to the current working
              directory when called from the CLI.

    Raises:
        SystemExit: If *path* does not exist.
    """
    root = Path(path).resolve()

    if not root.exists():
        console.print(f"[bold red]Path not found:[/bold red] {path}")
        raise SystemExit(1)

    console.print()
    console.print(Panel(f"[bold cyan]Cleaning[/bold cyan] [white]{root}[/white]", expand=False))
    console.print()

    removed_files: int = 0
    removed_dirs: int = 0
    freed_bytes: int = 0

    for pattern, kind in _JUNK_PATTERNS:
        if kind == "dir":
            for match in root.rglob(pattern):
                if match.is_dir():
                    size = sum(f.stat().st_size for f in match.rglob("*") if f.is_file())
                    freed_bytes += size
                    shutil.rmtree(match)
                    removed_dirs += 1
                    console.print(
                        f"  [red]removed[/red]  "
                        f"[dim]{match.relative_to(root)}[/dim]  "
                        f"[dim cyan]{_format_size(size)}[/dim cyan]"
                    )
        else:
            for match in root.rglob(pattern):
                if match.is_file():
                    freed_bytes += match.stat().st_size
                    match.unlink()
                    removed_files += 1
                    console.print(
                        f"  [red]removed[/red]  [dim]{match.relative_to(root)}[/dim]"
                    )

    console.print()

    if removed_files == 0 and removed_dirs == 0:
        console.print("  [bold green]Already clean![/bold green] Nothing to remove.\n")
        return

    console.print(
        f"  [bold green]Done![/bold green] "
        f"Removed [white]{removed_dirs} folders[/white] and "
        f"[white]{removed_files} files[/white]. "
        f"Freed [cyan]{_format_size(freed_bytes)}[/cyan].\n"
    )
