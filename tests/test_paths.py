"""Tests for file path validation and the optional allowed-directories restriction."""

import os
from pathlib import Path

import pytest

from saft_mcp.config import settings
from saft_mcp.exceptions import SaftPathError
from saft_mcp.paths import allowed_dirs, validate_file_path, validate_output_path


def _xml(directory: Path, name: str = "saft.xml") -> Path:
    f = directory / name
    f.write_text("<AuditFile/>")
    return f


@pytest.fixture
def restrict_to(monkeypatch):
    """Set SAFT_MCP_ALLOWED_DIRS for one test."""

    def _set(*dirs: Path) -> None:
        monkeypatch.setattr(settings, "allowed_dirs", os.pathsep.join(str(d) for d in dirs))

    return _set


class TestAllowedDirs:
    def test_empty_by_default(self, monkeypatch):
        monkeypatch.setattr(settings, "allowed_dirs", "")
        assert allowed_dirs() == []

    def test_split_on_pathsep_and_resolved(self, restrict_to, tmp_path):
        a = tmp_path / "a"
        b = tmp_path / "b"
        restrict_to(a, b / ".." / "b")
        assert allowed_dirs() == [os.path.realpath(a), os.path.realpath(b)]


class TestValidateFilePathRestriction:
    def test_unrestricted_accepts_any_directory(self, monkeypatch, tmp_path):
        monkeypatch.setattr(settings, "allowed_dirs", "")
        f = _xml(tmp_path)
        assert validate_file_path(str(f)) == os.path.realpath(f)

    def test_accepts_file_inside_allowed_dir(self, restrict_to, tmp_path):
        inside = tmp_path / "inside"
        inside.mkdir()
        f = _xml(inside)
        restrict_to(inside)
        assert validate_file_path(str(f)) == os.path.realpath(f)

    def test_rejects_file_outside_allowed_dirs(self, restrict_to, tmp_path):
        inside = tmp_path / "inside"
        inside.mkdir()
        f = _xml(tmp_path, "outside.xml")
        restrict_to(inside)
        with pytest.raises(SaftPathError, match="outside the allowed directories"):
            validate_file_path(str(f))

    def test_rejects_dotdot_escape(self, restrict_to, tmp_path):
        inside = tmp_path / "inside"
        inside.mkdir()
        _xml(tmp_path, "outside.xml")
        restrict_to(inside)
        with pytest.raises(SaftPathError):
            validate_file_path(str(inside / ".." / "outside.xml"))

    def test_rejects_symlink_escape(self, restrict_to, tmp_path):
        inside = tmp_path / "inside"
        inside.mkdir()
        target = _xml(tmp_path, "outside.xml")
        (inside / "link.xml").symlink_to(target)
        restrict_to(inside)
        with pytest.raises(SaftPathError):
            validate_file_path(str(inside / "link.xml"))

    def test_rejects_sibling_with_common_prefix(self, restrict_to, tmp_path):
        inside = tmp_path / "data"
        inside.mkdir()
        sibling = tmp_path / "data-other"
        sibling.mkdir()
        f = _xml(sibling)
        restrict_to(inside)
        with pytest.raises(SaftPathError):
            validate_file_path(str(f))

    def test_outside_path_does_not_reveal_existence(self, restrict_to, tmp_path):
        inside = tmp_path / "inside"
        inside.mkdir()
        restrict_to(inside)
        with pytest.raises(SaftPathError, match="outside the allowed directories"):
            validate_file_path(str(tmp_path / "missing.xml"))


class TestValidateOutputPath:
    def test_accepts_new_csv(self, monkeypatch, tmp_path):
        monkeypatch.setattr(settings, "allowed_dirs", "")
        out = tmp_path / "out.csv"
        assert validate_output_path(str(out), overwrite=False) == Path(os.path.realpath(out))

    def test_rejects_other_extensions(self, tmp_path):
        with pytest.raises(SaftPathError, match="Expected .csv"):
            validate_output_path(str(tmp_path / ".zshrc"), overwrite=False)

    def test_rejects_existing_file_without_overwrite(self, tmp_path):
        out = tmp_path / "out.csv"
        out.write_text("keep me")
        with pytest.raises(SaftPathError, match="already exists"):
            validate_output_path(str(out), overwrite=False)

    def test_accepts_existing_file_with_overwrite(self, monkeypatch, tmp_path):
        monkeypatch.setattr(settings, "allowed_dirs", "")
        out = tmp_path / "out.csv"
        out.write_text("old")
        assert validate_output_path(str(out), overwrite=True) == Path(os.path.realpath(out))

    def test_rejects_directory(self, tmp_path):
        d = tmp_path / "dir.csv"
        d.mkdir()
        with pytest.raises(SaftPathError, match="not a file"):
            validate_output_path(str(d), overwrite=True)

    def test_resolves_symlink_to_its_target(self, restrict_to, tmp_path):
        inside = tmp_path / "inside"
        inside.mkdir()
        target = tmp_path / "victim.csv"
        target.write_text("old")
        (inside / "link.csv").symlink_to(target)
        restrict_to(inside)
        with pytest.raises(SaftPathError, match="outside the allowed directories"):
            validate_output_path(str(inside / "link.csv"), overwrite=True)

    def test_rejects_output_outside_allowed_dirs(self, restrict_to, tmp_path):
        inside = tmp_path / "inside"
        inside.mkdir()
        restrict_to(inside)
        with pytest.raises(SaftPathError, match="outside the allowed directories"):
            validate_output_path(str(tmp_path / "out.csv"), overwrite=False)

    def test_accepts_output_inside_allowed_dirs(self, restrict_to, tmp_path):
        inside = tmp_path / "inside"
        inside.mkdir()
        restrict_to(inside)
        out = inside / "sub" / "out.csv"
        assert validate_output_path(str(out), overwrite=False) == Path(os.path.realpath(out))
