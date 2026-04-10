import shutil
import subprocess
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import print as rprint

console = Console()

TOOLS = [
    ("python",    ["python", "--version"],   "Core language"),
    ("python3",   ["python3", "--version"],  "Core language (unix)"),
    ("pip",       ["pip", "--version"],      "Package manager"),
    ("git",       ["git", "--version"],      "Version control"),
    ("node",      ["node", "--version"],     "JavaScript runtime"),
    ("npm",       ["npm", "--version"],      "Node package manager"),
    ("docker",    ["docker", "--version"],   "Containerization"),
    ("code",      ["code", "--version"],     "VS Code editor"),
    ("poetry",    ["poetry", "--version"],   "Python packaging tool"),
    ("uvicorn",   ["uvicorn", "--version"],  "ASGI server"),
    ("flask",     ["flask", "--version"],    "Flask framework"),
    ("typer",     ["typer", "--version"],    "CLI framework"),
]


def get_version(cmd: list[str]) -> str | None:
    """Run a version command and return the first line of output, or None."""
    if not shutil.which(cmd[0]):
        return None
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=5,
        )
        output = (result.stdout or result.stderr).strip()
        return output.split("\n")[0] if output else "installed"
    except Exception:
        return None


def check_command():
    console.print()
    console.print(Panel("[bold cyan]🔍 Dev Environment Check[/bold cyan]", expand=False))
    console.print()

    table = Table(show_header=True, header_style="bold magenta", box=None, padding=(0, 2))
    table.add_column("Tool", style="bold white", width=14)
    table.add_column("Status", width=12)
    table.add_column("Version / Info", style="dim")
    table.add_column("Purpose", style="dim")

    installed_count = 0
    missing_count = 0

    seen = set()

    for name, cmd, purpose in TOOLS:
        if name in seen:
            continue
        seen.add(name)

        version = get_version(cmd)
        if version:
            status = "[bold green]✓ found[/bold green]"
            version_text = version
            installed_count += 1
        else:
            status = "[red]✗ missing[/red]"
            version_text = f"[dim]install: {cmd[0]}[/dim]"
            missing_count += 1

        table.add_row(name, status, version_text, purpose)

    console.print(table)
    console.print()
    console.print(
        f"  [bold green]{installed_count} installed[/bold green]  "
        f"[red]{missing_count} missing[/red]"
    )
    console.print()
