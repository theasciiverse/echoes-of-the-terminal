"""The session log. LOG_LEVEL=info writes the runs, cases and answers to standard error,
LOG_LEVEL=debug also every line the player types and the texts on the screen:

    LOG_LEVEL=info echoes-of-the-terminal 2>echoes.log

Without the variable, or when standard error is the terminal the game draws on, nothing is written."""

import logging
import os
import sys

log = logging.getLogger("echoes")
log.addHandler(logging.NullHandler())
log.propagate = False
log.setLevel(logging.CRITICAL + 1)


def start_log(version: str, language: str) -> None:
    level = {"debug": logging.DEBUG, "info": logging.INFO, "warn": logging.WARNING, "warning": logging.WARNING,
             "error": logging.ERROR}.get(os.environ.get("LOG_LEVEL", "").strip().lower())
    if level is None or sys.stderr is None or sys.stderr.isatty():
        return
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(logging.Formatter("%(relativeCreated)d %(levelname)s %(message)s"))
    log.addHandler(handler)
    log.setLevel(level)
    log.info("start version=%s language=%s", version, language)
