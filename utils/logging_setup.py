"""One log format for the app and for the scripts that use the backend.

Lines go to stdout, which Render keeps as the service log. They carry an
attempt or user id at most, never an email, a name, an address or an answer.
"""
import logging
import os
import sys


def configure_logging():
    level = os.environ.get('LOG_LEVEL', 'INFO').strip().upper()
    # An unknown level name would raise and stop the program starting.
    if not isinstance(logging.getLevelName(level), int):
        level = 'INFO'
    logging.basicConfig(level=level, format='%(asctime)s %(levelname)s %(name)s: %(message)s',
                        stream=sys.stdout)
