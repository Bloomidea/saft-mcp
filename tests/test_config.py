"""Tests for the server settings."""

from saft_mcp.config import SaftMcpSettings


def test_allowed_dirs_read_from_environment(monkeypatch):
    monkeypatch.setenv("SAFT_MCP_ALLOWED_DIRS", "/srv/saft:/home/user/exports")
    assert SaftMcpSettings().allowed_dirs == "/srv/saft:/home/user/exports"


def test_no_unused_settings():
    """Only settings the code reads are exposed; a variable that does nothing misleads users."""
    fields = SaftMcpSettings.model_fields
    unused = (
        "transport",
        "http_host",
        "http_port",
        "rate_limit_per_minute",
        "rate_limit_burst",
        "streaming_threshold_bytes",
        "max_session_memory_bytes",
        "cancellation_check_interval",
        "default_xsd_version",
        "log_level",
        "log_format",
    )
    for name in unused:
        assert name not in fields


def test_removed_variables_in_environment_are_ignored(monkeypatch):
    """Existing client configs that still set a removed variable keep working."""
    monkeypatch.setenv("SAFT_MCP_LOG_LEVEL", "DEBUG")
    monkeypatch.setenv("SAFT_MCP_STREAMING_THRESHOLD_BYTES", "1")
    assert SaftMcpSettings().max_file_size_bytes == 500 * 1024 * 1024
