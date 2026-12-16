"""Unit tests for the py-audit read-only AST/pattern sweep."""

from __future__ import annotations

import sys
from pathlib import Path

SCRIPTS_DIR: Path = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from audit_sweep import main, scan_file


def test_scan_file_clean_module(tmp_path: Path) -> None:
    """Clean Python 3.14 module with .get() and bottom __all__ produces zero findings."""
    clean = tmp_path / "clean.py"
    clean.write_text(
        "from src.logger import logging\n\n\ndef greet(state: dict[str, str]) -> str:\n"
        '    logging.info("hi")\n    return state.get("name", "world")\n\n\n'
        '__all__: list[str] = ["greet"]\n',
        encoding="utf-8",
    )
    assert scan_file(clean) == []


def test_scan_file_catches_conventions_and_sinks(tmp_path: Path) -> None:
    """Scanner flags relative imports, direct logging, legacy typing, raw subscript, sinks, and missing __all__."""
    bad = tmp_path / "bad.py"
    bad.write_text(
        "import logging\n"
        "from typing import Optional\n"
        "from . import helper\n"
        "import subprocess\n"
        "import yaml\n\n"
        "def run(state: dict[str, str], x: Optional[str] = None) -> str:\n"
        '    yaml.load("a: 1")\n'
        '    subprocess.run("echo hi", shell=True)\n'
        "    ev" + 'al("1+1")\n'
        '    return state["k"]\n',
        encoding="utf-8",
    )
    findings = scan_file(bad)
    tags = "\n".join(findings)
    assert "[LOGGING]" in tags
    assert "[TYPING]" in tags
    assert "[IMPORT]" in tags
    assert "[SECURITY] Unsafe yaml.load()" in tags
    assert "[SECURITY] subprocess call with shell=True" in tags
    assert "[SECURITY] Dangerous call 'ev" + "al()'" in tags
    assert "[DEFENSIVE]" in tags
    assert "[EXPORTS]" in tags


def test_scan_file_allows_subscript_assignment_and_safe_yaml(tmp_path: Path) -> None:
    """Assignment targets on protected dicts and yaml.load(..., Loader=yaml.SafeLoader) are allowed."""
    ok = tmp_path / "ok.py"
    ok.write_text(
        "import yaml\n\n"
        "def update(configurable: dict[str, str]) -> object:\n"
        '    configurable["mode"] = "online"\n'
        '    return yaml.load("a: 1", Loader=yaml.SafeLoader)\n\n\n'
        '__all__: list[str] = ["update"]\n',
        encoding="utf-8",
    )
    assert scan_file(ok) == []


def test_main_strict_exit_code(tmp_path: Path) -> None:
    """--strict returns 1 when findings exist and 0 when clean."""
    bad = tmp_path / "bad.py"
    bad.write_text("x = 1\n", encoding="utf-8")
    assert main([str(bad), "--strict"]) == 1

    good = tmp_path / "good.py"
    good.write_text('x: int = 1\n__all__: list[str] = ["x"]\n', encoding="utf-8")
    assert main([str(good), "--strict"]) == 0


def test_scan_file_init_hygiene(tmp_path: Path) -> None:
    """__init__.py checks require docstring, sorted __all__, and no eager imports under app/."""
    src_pkg = tmp_path / "src"
    src_pkg.mkdir()
    clean_init = src_pkg / "__init__.py"
    clean_init.write_text(
        '"""Core package."""\n\nfrom src.mod import Alpha, Beta\n\n__all__: list[str] = ["Alpha", "Beta"]\n',
        encoding="utf-8",
    )
    assert scan_file(clean_init) == []

    app_pkg = tmp_path / "app"
    app_pkg.mkdir()
    bad_app_init = app_pkg / "__init__.py"
    bad_app_init.write_text(
        'from app.main import server\n\n__all__: list[str] = ["zebra", "alpha"]\n',
        encoding="utf-8",
    )
    tags = "\n".join(scan_file(bad_app_init))
    assert "Missing module docstring" in tags
    assert "Eager import in app __init__.py" in tags
    assert "not sorted alphabetically" in tags


__all__: list[str] = []
