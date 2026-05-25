import os
import subprocess
import sys
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich import print as rprint

console = Console()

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

TEMPLATES = {
    "python": {
        "main": 'def main():\n    print("Hello from {name}!")\n\n\nif __name__ == "__main__":\n    main()\n',
        "requirements": "# Add your dependencies here\n",
        "description": "A Python project",
        "run_cmd": "python main.py",
    },
    "flask": {
        "main": 'from flask import Flask\n\napp = Flask(__name__)\n\n\n@app.route("/")\ndef index():\n    return "<h1>Welcome to {name}!</h1>"\n\n\nif __name__ == "__main__":\n    app.run(debug=True)\n',
        "requirements": "flask>=3.0.0\n",
        "description": "A Flask web app",
        "run_cmd": "python main.py",
    },
    "fastapi": {
        "main": 'from fastapi import FastAPI\n\napp = FastAPI(title="{name}")\n\n\n@app.get("/")\ndef root():\n    return {{"message": "Welcome to {name}!"}}\n\n\n@app.get("/health")\ndef health():\n    return {{"status": "ok"}}\n',
        "requirements": "fastapi>=0.110.0\nuvicorn[standard]>=0.29.0\n",
        "description": "A FastAPI web app",
        "run_cmd": "uvicorn main:app --reload",
    },
    "django": {
        "main": '"""Run with: python main.py"""\nimport subprocess\nimport sys\n\nif __name__ == "__main__":\n    subprocess.run([sys.executable, "manage.py", "runserver"])\n',
        "requirements": "django>=5.0.0\n",
        "description": "A Django web app",
        "run_cmd": "python manage.py runserver",
    },
    "cli": {
        "main": 'import typer\nfrom rich import print as rprint\n\napp = typer.Typer(help="{name} CLI tool")\n\n\n@app.command()\ndef hello(name: str = typer.Argument("World", help="Who to greet")):\n    """Say hello."""\n    rprint(f"[bold green]Hello, {{name}}![/bold green]")\n\n\nif __name__ == "__main__":\n    app()\n',
        "requirements": "typer>=0.12.0\nrich>=13.0.0\n",
        "description": "A Python CLI tool",
        "run_cmd": "python main.py --help",
    },
}

README_TEMPLATE = """# {name}

> {description}

## Getting Started

```bash
pip install -r requirements.txt
```

```bash
{run_cmd}
```

## License
MIT
"""


def new_command(name: str, project_type: str, no_git: bool, no_venv: bool):
    project_type = project_type.lower()

    if project_type not in TEMPLATES:
        rprint(f"[bold red]Unknown type[/bold red] '{project_type}'. Available: {', '.join(TEMPLATES.keys())}")
        raise SystemExit(1)

    project_path = Path.cwd() / name

    if project_path.exists():
        rprint(f"[bold red]A folder named '{name}' already exists.[/bold red]")
        raise SystemExit(1)

    template = TEMPLATES[project_type]

    console.print()
    console.print(Panel(f"[bold cyan]Creating[/bold cyan] [white]{name}[/white] [dim]({project_type})[/dim]", expand=False))
    console.print()

    with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), console=console, transient=True) as progress:
        task = progress.add_task("Creating folder...", total=None)
        project_path.mkdir(parents=True)

        progress.update(task, description="Writing files...")
        (project_path / "main.py").write_text(template["main"].format(name=name), encoding="utf-8")
        (project_path / "requirements.txt").write_text(template["requirements"], encoding="utf-8")
        (project_path / ".gitignore").write_text(GITIGNORE, encoding="utf-8")
        (project_path / "README.md").write_text(
            README_TEMPLATE.format(name=name, description=template["description"], run_cmd=template["run_cmd"]),
            encoding="utf-8"
        )

        if not no_git:
            progress.update(task, description="Initializing git...")
            try:
                subprocess.run(["git", "init"], cwd=project_path, capture_output=True, check=True)
            except (subprocess.CalledProcessError, FileNotFoundError):
                pass

        if not no_venv:
            progress.update(task, description="Creating virtual environment...")
            try:
                subprocess.run([sys.executable, "-m", "venv", ".venv"], cwd=project_path, capture_output=True, check=True)
            except subprocess.CalledProcessError:
                pass

    console.print(f"  [bold green]Done![/bold green] {name} is ready.\n")
    console.print(f"  [dim]cd {name}[/dim]")
    if not no_venv:
        activate = r".venv\Scripts\activate" if sys.platform == "win32" else "source .venv/bin/activate"
        console.print(f"  [dim]{activate}[/dim]")
    console.print(f"  [dim]pip install -r requirements.txt[/dim]")
    console.print(f"  [dim]{template['run_cmd']}[/dim]")
    console.print()