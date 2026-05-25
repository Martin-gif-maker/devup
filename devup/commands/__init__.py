"""devup.commands -- Typer command implementations.

Each module in this package exposes a single public function that is wired
up as a Typer sub-command in :mod:`devup.main`:

* :func:`devup.commands.new.new_command`     -- scaffold a new project
* :func:`devup.commands.check.check_command` -- check dev-tool versions
* :func:`devup.commands.clean.clean_command` -- remove build artefacts
"""
