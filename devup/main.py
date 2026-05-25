"""devup -- CLI entrypoint.

Registers the three sub-commands (new, check, clean) and wires up the
--version flag. Run ``devup --help`` to see all options.
"""
from __future__ import annotations

import typer
from rich import print as rprint
from rich.console import Console

from devup import __version__
from devup.commands.check import check_command
from devup.commands.clean import clean_command
from devup.commands.new import new_command

app = typer.Typer(
    name="devup",
    help="Instantly scaffold new projects and manage your dev environment.",
    add_completion=False,
)

console = Console()


# ---------------------------------------------------------------------------
# Version flag
# ---------------------------------------------------------------------------
def _version_callback(value: bool) -> None:
    if value:
        rprint(f"[bold cyan]devup[/bold cyan] version [bold]{__version__}[/bold]")
        raise typer.Exit()


@app.callback()
def _main(
    version: bool = typer.Option(
        None,
        "--version", "-v",
        callback=_version_callback,
        is_eager=True,
        help="Show the version and exit.",
    ),
) -> None:
    """devup -- your personal dev environment assistant."""


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------
@app.command()
def new(
    name: str = typer.Argument(..., help="Name of the new project."),
    type: str = typer.Option(
        "python",
        "--type", "-t",
        help="Project type: python | flask | fastapi | django | cli",
    ),
    no_git: bool = typer.Option(
        False,
        "--no-git",
        help="Skip git init.",
    ),
    no_venv: bool = typer.Option(
        False,
        "--no-venv",
        help="Skip virtual environment creation.",
    ),
) -> None:
    """Create a new project with the right structure, venv, and config files."""
    new_command(name, type, no_git=no_git, no_venv=no_venv)


@app.command()
def check() -> None:
    """Check which dev tools are installed on your system."""
    check_command()


@app.command()
def clean(
    path: str = typer.Argument(".", help="Path to clean (default: current directory)."),
) -> None:
    """Remove __pycache__, .pyc files, and other build artifacts from a project."""
    clean_command(path)


if __name__ == "__main__":
    app()
