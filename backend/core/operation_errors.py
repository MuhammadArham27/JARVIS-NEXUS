"""Recoverable boundary errors for local API operations.

Unexpected programming defects must propagate to the ASGI error boundary.
Never include provider exception details in public fallback responses.
"""
import imaplib
import sqlite3
from subprocess import SubprocessError  # nosec B404

import httpx
from cryptography.exceptions import InvalidSignature, InvalidTag

EXPECTED_OPERATION_ERRORS = (
    OSError, ValueError, RuntimeError, KeyError, ImportError, TypeError,
    sqlite3.Error, httpx.HTTPError, SubprocessError,
    InvalidSignature, InvalidTag, imaplib.IMAP4.error,
)
