"""devup new -- project scaffolding command.

Creates a new project directory with a main.py, requirements.txt,
.gitignore, and README.md. Optionally initialises a git repo and a
Python virtual environment.

Supported project types
-----------------------
python  -- plain Python script
flask   -- Flask web application
fastapi -- FastAPI web application
django  -- Django web application
cli     -- Typer + Rich CLI tool
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from rich import print as rprint
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

console = Console()

# ---------------------------------------------------------------------------
# File templates
# ---------------------------------------------------------------------------
_GITIGNORE = """.venv/
__pycache__/
*.pyc
*.pyo
.env
.DS_Store
dist/
build/
*.egg-info/
"""

_TEMPLATES: dict[str, dict[str, str]] = {
    "python": {
        "main": 'def main():\n    print("Hello from {name}!")\n\n\nif __name__ == "__main__":\n    main()\n',
        "requirements": "# Add your dependencies here\n",
        "description": "A Python project",
        "run_cmd": "python main.py",
    },
    "flask": {
        "main": (
            'from flask import Flask\n\n'
            'app = Flask(__name__)\n\n\n'
            '@app.route("/")\n'
            'def index():\n'
            '    return "<h1>Welcome to {name}!</h1>"\n\n\n'
            'if __name__ == "__main__":\n'
            '    app.run(debug=True)\n'
        ),
        "requirements": "flask>=3.0.0\n",
        "description": "A Flask web application",
        "run_cmd": "python main.py",
    },
    "fastapi": {
        "main": (
            'from fastapi import FastAPI\n\n'
            'app = FastAPI(title="{name}")\n\n\n'
            '@app.get("/")\n'
            'def root():\n'
            '    return {{"message": "Welcome to {name}!"}}\n\n\n'
            '@app.get("/health")\n'
            'def health():\n'
            '    return {{"status": "ok"}}\n'
        ),
        "requirements": "fastapi>=0.110.0\nuvicorn[standard]>=0.29.0\n",
        "description": "A FastAPI web application",
        "run_cmd": "uvicorn main:app --reload",
    },
    "django": {
        "main": (
            '"""Run with: python main.py"""\n'
            'import subprocess\nimport sys\n\n'
            'if __name__ == "__main__":\n'
            '    subprocess.run([sys.executable, "manage.py", "runserver"])\n'
        ),
        "requirements": "django>=5.0.0\n",
        "description": "A Django web application",
        "run_cmd": "python manage.py runserver",
    },
    "cli": {
        "main": (
            'import typer\n'
            'from rich import print as rprint\n\n'
            'app = typer.Typer(help="{name} CLI tool")\n\n\n'
            '@app.command()\n'
            'def hello(name: str = typer.Argument("World", help="Who to greet")):\n'
            '    """Say hello."""\n'
            '    rprint(f"[bold green]Hello, {{name}}![/bold green]")\n\n\n'
            'if __name__ == "__main__":\n'
            '    app()\n'
        ),
        "requirements": "typer>=0.12.0\nrich>=13.0.0\n",
        "description": "A Python CLI tool",
        "run_cmd": "python main.py --help",
    },
}

_README_TEMPLATE = """# {name}

> {description}

## Getting started

```bash
pip install -r requirements.txt
```

```bash
{run_cmd}
```

## License

MIT
"""


# ---------------------------------------------------------------------------
# Command implementation
# ---------------------------------------------------------------------------
def new_command(name: str, project_type: str, *, no_git: bool = False, no_venv: bool = False) -> None:
    """Scaffold a new project directory.

    Creates the project folder, writes starter files, optionally runs
    ``git init`` and ``python -m venv .venv``.

    Args:
        name:         Name of the new project (becomes the directory name).
        project_type: One of: python, flask, fastapi, django, cli.
        no_git:       If True, skip ``git init``.
        no_venv:      If True, skip virtual environment creation.
    """
    project_type = project_type.lower()

    if project_type not in _TEMPLATES:
        rprint(
            f"[bold red]Unknown type[/bold red] '{project_type}'. "
            f"Available: {', '.join(_TEMPLATES)}"
        )
        raise SystemExit(1)

    project_path = Path.cwd() / name

    if project_path.exists():
        rprint(f"[bold red]A folder named '{name}' already exists.[/bold red]")
        raise SystemExit(1)

    template = _TEMPLATES[project_type]

    console.print()
    console.print(Panel(
        f"[bold cyan]Creating[/bold cyan] [white]{name}[/white] [dim]({project_type})[/dim]",
        expand=False,
    ))
    console.print()

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
        transient=True,
    ) as progress:
        task = progress.add_task("Creating folder...", total=None)
        project_path.mkdir(parents=True)

        progress.update(task, description="Writing files...")
        (project_path / "main.py").write_text(
            template["main"].format(name=name), encoding="utf-8"
        )
        (project_path / "requirements.txt").write_text(template["requirements"], encoding="utf-8")
        (project_path / ".gitignore").write_text(_GITIGNORE, encoding="utf-8")
        (project_path / "README.md").write_text(
            _README_TEMPLATE.format(
                name=name,
                description=template["description"],
                run_cmd=template["run_cmd"],
            ),
            encoding="utf-8",
        )

        if not no_git:
            progress.update(task, description="Initialising git...")
            try:
                subprocess.run(
                    ["git", "init"],
                    cwd=project_path,
                    capture_output=True,
                    check=True,
                )
            except (subprocess.CalledProcessError, FileNotFoundError):
                pass  # git not available -- silently skip

        if not no_venv:
            progress.update(task, description="Creating virtual environment...")
            try:
                subprocess.run(
                    [sys.executable, "-m", "venv", ".venv"],
                    cwd=project_path,
                    capture_output=True,
                    check=True,
                )
            except subprocess.CalledProcessError:
                pass  # venv creation failed -- silently skip

    console.print(f"  [bold green]Done![/bold green] {name} is ready.\n")
    console.print(f"  [dim]cd {name}[/dim]")
    if not no_venv:
        activate = (
            r".venv\Scripts\activate" if sys.platform == "win32"
            else "source .venv/bin/activate"
        )
        console.print(f"  [dim]{activate}[/dim]")
    console.print("  [dim]pip install -r requirements.txt[/dim]")
    console.print(f"  [dim]{template['run_cmd']}[/dim]")
    console.print()
