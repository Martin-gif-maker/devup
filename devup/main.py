import typer
from rich.console import Console
from rich.panel import Panel
from rich import print as rprint

from devup.commands.new import new_command
from devup.commands.check import check_command
from devup.commands.clean import clean_command
from devup import __version__

app = typer.Typer(
    name="devup",
    help="🚀 Instantly set up dev environments with one command.",
    add_completion=False,
)

console = Console()


def version_callback(value: bool):
    if value:
        rprint(f"[bold cyan]devup[/bold cyan] version [bold]{__version__}[/bold]")
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        None, "--version", "-v", callback=version_callback, is_eager=True,
        help="Show the version and exit."
    )
):
    pass


@app.command()
def new(
    name: str = typer.Argument(..., help="Name of your new project"),
    type: str = typer.Option(
        "python",
        "--type", "-t",
        help="Project type: python | flask | fastapi | cli"
    ),
):
    """🆕 Create a new project with the right structure, venv, and config files."""
    new_command(name, type)


@app.command()
def check():
    """🔍 Check which dev tools are installed on your system."""
    check_command()


@app.command()
def clean(
    path: str = typer.Argument(".", help="Path to clean (default: current directory)")
):
    """🧹 Remove __pycache__, .pyc files, and other junk from your project."""
    clean_command(path)


if __name__ == "__main__":
    app()
