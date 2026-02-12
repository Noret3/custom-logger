"""Console formatter for log output.

Provides ``get_console_formatter`` for local console output using
the project's standard format and date format.
"""

import logging

from .constants import CONSOLE_DATEFMT, CONSOLE_FORMAT


def get_console_formatter() -> logging.Formatter:
    """Create a pre-configured console log formatter.

    Returns:
        A ``logging.Formatter`` using the project's standard console format
        and date format.
    """
    return logging.Formatter(CONSOLE_FORMAT, datefmt=CONSOLE_DATEFMT)
