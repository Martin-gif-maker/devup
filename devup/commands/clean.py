import shutil
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich import print as rprint

console = Console()

JUNK_PATTERNS = [
    ("__pycache__", "dir"),
    ("*.pyc",       "file"),
    ("*.pyo",       "file"),
    (".pytest_cache", "dir"),
    ("*.egg-info",  "dir"),
    (".mypy_cache", "dir"),
    (".ruff_cache", "dir"),
    ("htmlcov",     "dir"),
    (".coverage",   "file"),
]


def clean_command(path: str):
    root = Path(path).resolve()

    if not root.exists():
        rprint(f"[bold red]✗[/bold red] Path not found: [yellow]{path}[/yellow]")
        raise SystemExit(1)

    console.print()
    console.print(Panel(
        f"[bold cyan]🧹 Cleaning[/bold cyan] [white]{root}[/white]",
        expand=False
    ))
    console.print()

    removed_files = 0
    removed_dirs = 0
    freed_bytes = 0

    for pattern, kind in JUNK_PATTERNS:
        if kind == "dir":
            for match in root.rglob(pattern):
                if match.is_dir():
                    size = sum(f.stat().st_size for f in match.rglob("*") if f.is_file())
                    freed_bytes += size
                    shutil.rmtree(match)
                    removed_dirs += 1
                    console.print(f"  [red]removed[/red]  [dim]{match.relative_to(root)}[/dim]")
        else:
            for match in root.rglob(pattern):
                if match.is_file():
                    freed_bytes += match.stat().st_size
                    match.unlink()
                    removed_files += 1
                    console.print(f"  [red]removed[/red]  [dim]{match.relative_to(root)}[/dim]")

    console.print()

    if removed_files == 0 and removed_dirs == 0:
        console.print("  [bold green]✓ Already clean![/bold green] Nothing to remove.\n")
        return

    freed_kb = freed_bytes / 1024
    freed_display = f"{freed_kb:.1f} KB" if freed_kb < 1024 else f"{freed_kb/1024:.2f} MB"

    console.print(
        f"  [bold green]✓ Done![/bold green] "
        f"Removed [white]{removed_dirs} folders[/white] and [white]{removed_files} files[/white]. "
        f"Freed [cyan]{freed_display}[/cyan].\n"
    )
