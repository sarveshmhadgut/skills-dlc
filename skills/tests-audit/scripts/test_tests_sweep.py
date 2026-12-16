"""Unit tests for the tests-audit read-only pytest AST scanner."""

from __future__ import annotations

import sys
from pathlib import Path

SCRIPTS_DIR: Path = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from tests_sweep import find_untested_modules, main, scan_test_file


def test_scan_test_file_flags_anti_patterns(tmp_path: Path) -> None:
    """Scanner flags assertion-less tests, skip/xfail, assert True, except pass, and time.sleep."""
    bad = tmp_path / "test_bad.py"
    bad.write_text(
        "import time\n"
        "import pytest\n\n"
        "@pytest.mark.skip(reason='later')\n"
        "def test_empty() -> None:\n"
        "    time.sleep(0.1)\n"
        "    try:\n"
        "        x = 1\n"
        "    except Exception:\n"
        "        pass\n\n"
        "def test_tautology() -> None:\n"
        "    assert True\n",
        encoding="utf-8",
    )
    tags = "\n".join(scan_test_file(bad))
    assert "[TEST-ASSERT] 'test_empty'" in tags
    assert "[TEST-SKIP]" in tags
    assert "[TEST-FLAKY]" in tags
    assert "[TEST-SWALLOW]" in tags
    assert "[TEST-TAUTOLOGY]" in tags


def test_scan_test_file_accepts_pytest_raises_and_mock_assert(tmp_path: Path) -> None:
    """Tests using pytest.raises or mock.assert_called_once pass without [TEST-ASSERT]."""
    good = tmp_path / "test_good.py"
    good.write_text(
        "import pytest\nfrom unittest.mock import MagicMock\n\n"
        "def test_raises() -> None:\n"
        "    with pytest.raises(ValueError):\n"
        "        raise ValueError('boom')\n\n"
        "def test_mock() -> None:\n"
        "    m = MagicMock()\n"
        "    m()\n"
        "    m.assert_called_once()\n",
        encoding="utf-8",
    )
    assert scan_test_file(good) == []


def test_find_untested_modules_and_main(tmp_path: Path) -> None:
    """Module gap check ignores __init__.py and flags modules lacking test_<name>.py."""
    src = tmp_path / "src"
    src.mkdir()
    (src / "__init__.py").write_text("", encoding="utf-8")
    (src / "alpha.py").write_text("x = 1\n", encoding="utf-8")
    (src / "beta.py").write_text("y = 2\n", encoding="utf-8")

    tests = tmp_path / "tests"
    tests.mkdir()
    (tests / "test_alpha.py").write_text(
        "def test_a() -> None:\n    assert True is not False\n", encoding="utf-8"
    )

    gaps = find_untested_modules([src], [tests / "test_alpha.py"])
    assert len(gaps) == 1
    assert "test_beta.py" in gaps[0]
    assert main([str(tests), "--strict"]) == 0


__all__: list[str] = []
