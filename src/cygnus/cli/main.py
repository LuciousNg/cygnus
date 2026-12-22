"""Installed Cygnus command line."""

from pathlib import Path
from typing import Annotated

import typer

from cygnus.application.use_cases.check_config import check_config
from cygnus.config.loader import ConfigError

app = typer.Typer(
    help="Cygnus CI/CD repair agent.",
    add_completion=False,
    pretty_exceptions_show_locals=False,
)
config_app = typer.Typer(help="Inspect local Cygnus configuration.")
app.add_typer(config_app, name="config")


@config_app.command("validate")
def validate_config(
    path: Annotated[Path, typer.Option("--config", "-c", help="YAML configuration file.")] = Path(
        ".cygnus.yml"
    ),
) -> None:
    """Validate a local YAML file and report its status."""
    try:
        check_config(path)
    except ConfigError as error:
        typer.echo(f"{error.code.value}: {error}", err=True)
        raise typer.Exit(code=2) from None
    typer.echo("Configuration is valid.")
