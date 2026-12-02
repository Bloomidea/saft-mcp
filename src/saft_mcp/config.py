"""Centralized configuration with sensible defaults, overridable via env vars."""

from pydantic_settings import BaseSettings


class SaftMcpSettings(BaseSettings):
    model_config = {"env_prefix": "SAFT_MCP_"}

    # Parser
    max_file_size_bytes: int = 500 * 1024 * 1024  # 500 MB
    encoding_detect_bytes: int = 16 * 1024  # 16 KB for chardet

    # Session
    session_timeout_seconds: int = 1800  # 30 min
    max_concurrent_sessions: int = 5

    # Query defaults
    default_query_limit: int = 50
    max_query_limit: int = 500

    # File access: directories the server may read from and write to, separated by
    # os.pathsep (":" on macOS/Linux, ";" on Windows). Empty means no restriction.
    allowed_dirs: str = ""


settings = SaftMcpSettings()
