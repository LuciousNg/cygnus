"""Validate local configuration and record a safe outcome."""

from pathlib import Path

from cygnus.config.loader import ConfigError, load_config
from cygnus.observability.run_events import ConfigCheckEvents


def check_config(path: Path) -> None:
    events = ConfigCheckEvents()
    events.started()
    try:
        load_config(path)
    except ConfigError as error:
        events.finished(error.code)
        raise
    events.finished()
