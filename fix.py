"""Rewrites new.py with all encoding fixes applied."""

content = '''import os
import subprocess
import sys
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich import print as rprint

console = Console()

# Templates
GITIGNORE = """.venv/
__pycache__/
*.pyc
*.pyo
.env
.DS_Store
dist/
build/
*.egg-info/
"""

PYTHON_MAIN = \'\'\'def main():
    print("Hello from {name}!")


if __name__ == "__main__":
    main()
\'\'\'

PYTHON_REQUIREMENTS = """# Add your dependencies here
"""

FLASK_MAIN = \'\'\'from flask import Flask

app = Flask(__name__)


@app.route("/")
def index():
    return "<h1>Welcome to {name}!</h1>"


if __name__ == "__main__":
    app.run(debug=True)
\'\'\'

FLASK_REQUIREMENTS = """flask>=3.0.0
"""

FASTAPI_MAIN = \'\'\'from fastapi import FastAPI

app = FastAPI(title="{name}")


@app.get("/")
def root():
    return {{"message": "Welcome to {name}!"}}


@app.get("/health")
def health():
    return {{"status": "ok"}}
\'\'\'

FASTAPI_REQUIREMENTS = """fastapi>=0.110.0
uvicorn[standard]>=0.29.0
"""

CLI_MAIN = \'\'\'import typer
from rich import print as rprint

app = typer.Typer(help="{name} CLI tool")


@app.command()
def hello(name: str = typer.Argument("World", help="Who to greet")):
    """Say hello."""
    rprint(f"[bold green]Hello, {{name}}![/bold green]")


if __name__ == "__main__":
    app()
\'\'\'

CLI_REQUIREMENTS = """typer>=0.12.0
rich>=13.0.0
"""

README_TEMPLATE = """# {name}

> {description}

## Getting Started

### Install dependencies
```bash
pip install -r requirements.txt
```

### Run the project
```bash
{run_cmd}
```

## License
MIT
"""

TEMPLATES = {
    "python": {
        "main": PYTHON_MAIN,
        "requirements": PYTHON_REQUIREMENTS,
        "description": "A Python project",
        "run_cmd": "python main.py",
    },
    "flask": {
        "main": FLASK_MAIN,
        "requirements": FLASK_REQUIREMENTS,
        "description": "A Flask web app",
        "run_cmd": "python main.py",
    },
    "fastapi": {
        "main": FASTAPI_MAIN,
        "requirements": FASTAPI_REQUIREMENTS,
        "description": "A FastAPI web app",
        "run_cmd": "uvicorn main:app --reload",
    },
    "cli": {
        "main": CLI_MAIN,
        "requirements": CLI_REQUIREMENTS,
        "description": "A Python CLI tool",
        "run_cmd": "python main.py --help",
    },
}


def new_command(name: str, project_type: str):
    project_type = project_type.lower()

    if project_type not in TEMPLATES:
        rprint(f"[bold red]x[/bold red] Unknown project type \'[yellow]{project_type}[/yellow]\'.")
        rprint(f"  Available types: [cyan]{\', \'.join(TEMPLATES.keys())}[/cyan]")
        raise SystemExit(1)

    project_path = Path.cwd() / name

    if project_path.exists():
        rprint(f"[bold red]x[/bold red] A folder named \'[yellow]{name}[/yellow]\' already exists here.")
        raise SystemExit(1)

    template = TEMPLATES[project_type]

    console.print()
    console.print(Panel(
        f"[bold cyan]Creating [white]{name}[/white] ([green]{project_type}[/green])[/bold cyan]",
        expand=False
    ))
    console.print()

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
        transient=True,
    ) as progress:

        task = progress.add_task("Creating project folder...", total=None)
        project_path.mkdir(parents=True)
        progress.update(task, description="[green]done[/green] Project folder created")

        progress.update(task, description="Writing files...")
        (project_path / "main.py").write_text(
            template["main"].format(name=name), encoding="utf-8"
        )
        (project_path / "requirements.txt").write_text(
            template["requirements"], encoding="utf-8"
        )
        (project_path / ".gitignore").write_text(GITIGNORE, encoding="utf-8")
        (project_path / "README.md").write_text(
            README_TEMPLATE.format(
                name=name,
                description=template["description"],
                run_cmd=template["run_cmd"],
            ),
            encoding="utf-8"
        )
        progress.update(task, description="[green]done[/green] Files written")

        progress.update(task, description="Initializing git repo...")
        try:
            subprocess.run(
                ["git", "init"],
                cwd=project_path,
                capture_output=True,
                check=True,
            )
            progress.update(task, description="[green]done[/green] Git initialized")
        except (subprocess.CalledProcessError, FileNotFoundError):
            progress.update(task, description="[yellow]![/yellow] Git not found, skipping")

        progress.update(task, description="Creating virtual environment...")
        try:
            subprocess.run(
                [sys.executable, "-m", "venv", ".venv"],
                cwd=project_path,
                capture_output=True,
                check=True,
            )
            progress.update(task, description="[green]done[/green] Virtual environment created (.venv)")
        except subprocess.CalledProcessError:
            progress.update(task, description="[yellow]![/yellow] Could not create venv")

    console.print()
    console.print(f"  [bold green]Project ready![/bold green] [white]{name}[/white] created successfully.\\n")
    console.print(f"  [dim]Next steps:[/dim]")
    console.print(f"    [cyan]cd {name}[/cyan]")

    if sys.platform == "win32":
        console.print(f"    [cyan].venv\\\\Scripts\\\\activate[/cyan]")
    else:
        console.print(f"    [cyan]source .venv/bin/activate[/cyan]")

    console.print(f"    [cyan]pip install -r requirements.txt[/cyan]")
    console.print(f"    [cyan]{template[\'run_cmd\']}[/cyan]")
    console.print()
'''

with open("devup/commands/new.py", "w", encoding="utf-8") as f:
    f.write(content)

print("new.py fully rewritten! Now run: devup new my-app --type fastapi")
