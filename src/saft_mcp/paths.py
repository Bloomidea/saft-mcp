"""Validation of the file paths the tools receive from the MCP client.

Every path is resolved with os.path.realpath before any check, so ".." segments
and symlinks are judged by where they actually lead. When SAFT_MCP_ALLOWED_DIRS
is set, that resolved path must sit inside one of the listed directories; the
check runs before any existence test, so a refused path reveals nothing about
the file system.
"""

from __future__ import annotations

import os
from pathlib import Path

from saft_mcp.config import settings
from saft_mcp.exceptions import SaftFileTooLargeError, SaftParseError, SaftPathError

INPUT_EXTENSIONS = {".xml"}
OUTPUT_EXTENSIONS = {".csv"}


def allowed_dirs() -> list[str]:
    """Return the configured allowed directories, resolved. Empty means unrestricted."""
    return [
        os.path.realpath(os.path.expanduser(d.strip()))
        for d in settings.allowed_dirs.split(os.pathsep)
        if d.strip()
    ]


def _check_allowed(resolved: str, file_path: str) -> None:
    roots = allowed_dirs()
    if not roots:
        return
    for root in roots:
        if os.path.commonpath([resolved, root]) == root:
            return
    raise SaftPathError(
        f"Path is outside the allowed directories (SAFT_MCP_ALLOWED_DIRS): {file_path}"
    )


def validate_file_path(file_path: str) -> str:
    """Validate a SAF-T file to read and return its resolved path."""
    resolved = os.path.realpath(file_path)
    _check_allowed(resolved, file_path)

    if not os.path.exists(resolved):
        raise SaftParseError(f"File not found: {file_path}")

    if not os.path.isfile(resolved):
        raise SaftParseError(f"Path is not a file: {file_path}")

    _, ext = os.path.splitext(resolved)
    if ext.lower() not in INPUT_EXTENSIONS:
        raise SaftParseError(f"Unsupported file type: {ext}. Expected .xml")

    size = os.path.getsize(resolved)
    if size == 0:
        raise SaftParseError("File is empty (0 bytes)")

    if size > settings.max_file_size_bytes:
        raise SaftFileTooLargeError(
            f"File size {size / 1024 / 1024:.0f} MB exceeds limit of "
            f"{settings.max_file_size_bytes / 1024 / 1024:.0f} MB"
        )

    return resolved


def validate_output_path(file_path: str, overwrite: bool) -> Path:
    """Validate a CSV file to write and return its resolved path."""
    resolved = os.path.realpath(file_path)
    _check_allowed(resolved, file_path)

    _, ext = os.path.splitext(resolved)
    if ext.lower() not in OUTPUT_EXTENSIONS:
        raise SaftPathError(f"Unsupported output file type: {ext or '(none)'}. Expected .csv")

    if os.path.exists(resolved):
        if not os.path.isfile(resolved):
            raise SaftPathError(f"Output path is not a file: {file_path}")
        if not overwrite:
            raise SaftPathError(
                f"File already exists: {file_path}. Pass overwrite=true to replace it."
            )

    return Path(resolved)
