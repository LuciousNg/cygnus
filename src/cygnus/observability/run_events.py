"""Run-scoped JSON events with a fixed schema and no payload fields."""

import sys
from time import monotonic
from uuid import uuid4

import structlog

from cygnus.config.loader import ConfigErrorCode


class ConfigCheckEvents:
    def __init__(self) -> None:
        self.run_id = uuid4()
        self._started = monotonic()
        self._logger = structlog.BoundLogger(
            logger=structlog.PrintLogger(file=sys.stderr),
            processors=[
                structlog.processors.TimeStamper(fmt="iso", utc=True),
                structlog.processors.JSONRenderer(),
            ],
            context={"run_id": str(self.run_id), "stage": "config_validation"},
        )

    def started(self) -> None:
        self._logger.info("config_check_started", outcome="started")

    def finished(self, error: ConfigErrorCode | None = None) -> None:
        self._logger.info(
            "config_check_finished",
            outcome="passed" if error is None else "failed",
            elapsed_ms=round((monotonic() - self._started) * 1000),
            error_code=error.value if error is not None else None,
        )
