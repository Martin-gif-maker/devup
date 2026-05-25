"""devup check -- dev tool environment scanner.

Checks which common developer tools are installed and prints a
colour-coded table with their versions.
"""
from __future__ import annotations

import shutil
import subprocess

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()

# Each entry: (display_name, command_to_run, purpose_description)
_TOOLS: list[tuple[str, list[str], str]] = [
    ("python",    ["python", "--version"],    "Core language"),
    ("python3",   ["python3", "--version"],   "Core language (Unix)"),
    ("pip",       ["pip", "--version"],       "Package manager"),
    ("git",       ["git", "--version"],       "Version control"),
    ("node",      ["node", "--version"],      "JavaScript runtime"),
    ("npm",       ["npm", "--version"],       "Node package manager"),
    ("docker",    ["docker", "--version"],    "Containerisation"),
    ("code",      ["code", "--version"],      "VS Code"),
    ("poetry",    ["poetry", "--version"],    "Python packaging"),
    ("uvicorn",   ["uvicorn", "--version"],   "ASGI server"),
    ("gunicorn",  ["gunicorn", "--version"],  "WSGI server"),
    ("flask",     ["flask", "--version"],     "Flask framework"),
    ("typer",     ["typer", "--version"],     "CLI framework"),
    ("go",        ["go", "version"],          "Go language"),
    ("cargo",     ["cargo", "--version"],     "Rust package manager"),
    ("java",      ["java", "--version"],      "Java runtime"),
]


def _get_version(cmd: list[str]) -> str | None:
    """Run a version command and return the first line of output.

    Args:
        cmd: The command and arguments to run (e.g. ``["git", "--version"]``).

    Returns:
        The first line of stdout/stderr on success, or ``None`` if the
        tool is not installed or the command fails.
    """
    if not shutil.which(cmd[0]):
        return None
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
        output = (result.stdout or result.stderr).strip()
        return output.split("\n")[0] if output else "installed"
    except Exception:
        return None


def check_command() -> None:
    """Scan the system for common dev tools and print a status table.

    Deduplicates tool names so ``python`` and ``python3`` are only
    shown once even if both resolve on the PATH.
    """
    console.print()
    console.print(Panel("[bold cyan]Dev Environment Check[/bold cyan]", expand=False))
    console.print()

    table = Table(
        show_header=True,
        header_style="bold magenta",
        box=None,
        padding=(0, 2),
    )
    table.add_column("Tool",    style="bold white", width=12)
    table.add_column("Status",  width=12)
    table.add_column("Version", style="dim",        width=30)
    table.add_column("Purpose", style="dim")

    installed = 0
    missing = 0
    seen: set[str] = set()

    for name, cmd, purpose in _TOOLS:
        if name in seen:
            continue
        seen.add(name)

        version = _get_version(cmd)
        if version:
            status = "[bold green]found[/bold green]"
            installed += 1
        else:
            status = "[red]missing[/red]"
            version = ""
            missing += 1

        table.add_row(name, status, version, purpose)

    console.print(table)
    console.print()
    console.print(f"  [bold green]{installed} installed[/bold green]   [red]{missing} missing[/red]\n")
