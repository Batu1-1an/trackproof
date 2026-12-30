"""Packaging metadata checks (MIT license notice and PEP 639 metadata)."""

import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_license_file_and_mit_notice_exist():
    text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    assert "MIT License" in text
    assert "Copyright (c) 2026 Daniel Klose" in text
    assert "Modifications Copyright (c) 2026" in text


def test_pyproject_ships_license_and_has_no_duplicate_dependency():
    data = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    project = data["project"]
    assert project["license"] == "MIT"
    assert "LICENSE" in project["license-files"]
    deps = project["dependencies"]
    names = [d.split(">=")[0].split("==")[0].strip() for d in deps]
    assert len(names) == len(set(names)), "duplicate dependency names in pyproject.toml"
    assert "Typing :: Typed" in project["classifiers"]


def test_py_typed_marker_is_present():
    assert (ROOT / "src" / "trackproof" / "py.typed").exists()


def test_dependency_licenses_are_permissive():
    import subprocess
    import sys

    result = subprocess.run([sys.executable, "scripts/check_licenses.py"], capture_output=True, text=True, timeout=60)
    assert result.returncode == 0, result.stdout + result.stderr
