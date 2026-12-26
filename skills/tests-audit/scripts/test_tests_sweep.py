"""Unit tests for the tests-audit read-only pytest AST scanner."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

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


def test_find_untested_modules_skips_test_files_and_conftest(tmp_path: Path) -> None:
    """Test modules and conftest.py are not reported as source coverage gaps."""
    src = tmp_path / "src"
    src.mkdir()
    (src / "test_helper.py").write_text("x = 1\n", encoding="utf-8")
    (src / "conftest.py").write_text("x = 1\n", encoding="utf-8")
    (src / "feature.py").write_text("y = 2\n", encoding="utf-8")

    gaps = find_untested_modules([src], [])
    assert len(gaps) == 1
    assert "test_feature.py" in gaps[0]


def test_main_accepts_multiple_tests_dirs(tmp_path: Path) -> None:
    """Multiple tests_dir arguments combine test discovery across directories."""
    src = tmp_path / "src"
    src.mkdir()
    (src / "alpha.py").write_text("x = 1\n", encoding="utf-8")
    (src / "beta.py").write_text("y = 2\n", encoding="utf-8")

    tests_a = tmp_path / "tests_a"
    tests_a.mkdir()
    (tests_a / "test_alpha.py").write_text(
        "def test_a(x: int = 1) -> None:\n    assert x == 1\n", encoding="utf-8"
    )
    tests_b = tmp_path / "tests_b"
    tests_b.mkdir()
    (tests_b / "test_beta.py").write_text(
        "def test_b(y: int = 2) -> None:\n    assert y == 2\n", encoding="utf-8"
    )

    assert main([str(tests_a), str(tests_b), "--source", str(src), "--strict"]) == 0


def test_scan_test_file_ignores_parametrize_skip_substring(tmp_path: Path) -> None:
    """@pytest.mark.parametrize with a 'skip_flag' name is not flagged as a skip marker."""
    param = tmp_path / "test_param.py"
    param.write_text(
        "import pytest\n\n"
        '@pytest.mark.parametrize("skip_flag", [True])\n'
        "def test_param(skip_flag: bool) -> None:\n"
        "    assert skip_flag\n",
        encoding="utf-8",
    )
    assert scan_test_file(param) == []


def test_scan_test_file_flags_skip_markers_and_xfail(tmp_path: Path) -> None:
    """pytest.mark.skip, skipif, xfail, and mark.skip aliases are flagged."""
    markers = tmp_path / "test_markers.py"
    markers.write_text(
        "import pytest\n"
        "from pytest import mark, xfail\n\n"
        "@pytest.mark.skip(reason='later')\n"
        "def test_skip() -> None:\n"
        "    assert 1 == 1\n\n"
        "@pytest.mark.skipif(True, reason='condition')\n"
        "def test_skipif() -> None:\n"
        "    assert 1 == 1\n\n"
        "@pytest.mark.xfail(reason='known')\n"
        "def test_xfail_mark() -> None:\n"
        "    assert 1 == 1\n\n"
        "@mark.skip\n"
        "def test_mark_skip() -> None:\n"
        "    assert 1 == 1\n\n"
        "@xfail\n"
        "def test_bare_xfail() -> None:\n"
        "    assert 1 == 1\n",
        encoding="utf-8",
    )
    skip_findings = [f for f in scan_test_file(markers) if "[TEST-SKIP]" in f]
    assert len(skip_findings) == 5


def test_scan_test_file_flags_imported_sleep(tmp_path: Path) -> None:
    """from time import sleep (and aliases) are flagged alongside time.sleep()."""
    sleeps = tmp_path / "test_sleeps.py"
    sleeps.write_text(
        "from time import sleep\n"
        "from time import sleep as snooze\n\n"
        "def test_direct() -> None:\n"
        "    sleep(0.1)\n"
        "    assert 1 == 1\n\n"
        "def test_alias() -> None:\n"
        "    snooze(0.1)\n"
        "    assert 1 == 1\n",
        encoding="utf-8",
    )
    flaky = [f for f in scan_test_file(sleeps) if "[TEST-FLAKY]" in f]
    assert len(flaky) == 2


def test_scan_test_file_parse_errors(tmp_path: Path) -> None:
    """Invalid Python and non-UTF-8 test files return [PARSE] findings."""
    syntax_bad = tmp_path / "test_syntax_bad.py"
    syntax_bad.write_text("def broken(:\n", encoding="utf-8")
    assert "[PARSE] Could not parse test file" in "\n".join(scan_test_file(syntax_bad))

    binary_bad = tmp_path / "test_binary_bad.py"
    binary_bad.write_bytes(b"\xff\xfe\x00")
    assert "[PARSE] Could not parse test file" in "\n".join(scan_test_file(binary_bad))


def test_main_missing_targets_exit_nonzero(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Missing tests_dir or --source paths report errors to stderr and return 1."""
    tests = tmp_path / "tests"
    tests.mkdir()
    missing_tests = tmp_path / "missing-tests"
    assert main([str(missing_tests), "--strict"]) == 1
    captured = capsys.readouterr()
    assert str(missing_tests) in captured.err

    missing_source = tmp_path / "missing-src"
    assert main([str(tests), "--source", str(missing_source)]) == 1
    captured = capsys.readouterr()
    assert str(missing_source) in captured.err


def test_scan_test_file_flags_aliased_import_time_sleep(tmp_path: Path) -> None:
    """import time as <alias> flags <alias>.sleep() as flaky."""
    aliased = tmp_path / "test_aliased_sleep.py"
    aliased.write_text(
        "import time as clock\n\n"
        "def test_clock_sleep() -> None:\n"
        "    clock.sleep(0.5)\n"
        "    assert 1 == 1\n",
        encoding="utf-8",
    )
    flaky = [f for f in scan_test_file(aliased) if "[TEST-FLAKY]" in f]
    assert len(flaky) == 1


def test_scan_test_file_accepts_from_pytest_raises_and_warns(tmp_path: Path) -> None:
    """from pytest import raises, warns (and aliases) count as assertions."""
    good = tmp_path / "test_pytest_imports.py"
    good.write_text(
        "from pytest import raises, warns\n"
        "from pytest import raises as pytest_raises, warns as pytest_warns\n\n"
        "def test_direct_raises() -> None:\n"
        "    with raises(ValueError):\n"
        "        raise ValueError('boom')\n\n"
        "def test_direct_warns() -> None:\n"
        "    with warns(UserWarning):\n"
        "        pass\n\n"
        "def test_aliased_raises() -> None:\n"
        "    with pytest_raises(RuntimeError):\n"
        "        raise RuntimeError('boom')\n\n"
        "def test_aliased_warns() -> None:\n"
        "    with pytest_warns(DeprecationWarning):\n"
        "        pass\n",
        encoding="utf-8",
    )
    assert scan_test_file(good) == []


def test_main_supports_direct_file_targets(tmp_path: Path) -> None:
    """main() accepts direct test file paths as targets rather than just directories."""
    test_file = tmp_path / "test_standalone.py"
    test_file.write_text(
        "def test_ok() -> None:\n    assert True is not False\n",
        encoding="utf-8",
    )
    assert main([str(test_file), "--strict"]) == 0


def test_find_untested_modules_uses_root_relative_paths(tmp_path: Path) -> None:
    """Nested modules must match root-relative paths, not just final two segments."""
    src = tmp_path / "src"
    (src / "a" / "pkg").mkdir(parents=True)
    (src / "b" / "pkg").mkdir(parents=True)
    (src / "a" / "pkg" / "utils.py").write_text("x = 1\n", encoding="utf-8")
    (src / "b" / "pkg" / "utils.py").write_text("y = 2\n", encoding="utf-8")

    tests = tmp_path / "tests"
    (tests / "b" / "pkg").mkdir(parents=True)
    test_b = tests / "b" / "pkg" / "test_utils.py"
    test_b.write_text(
        "def test_ok(val: int = 1) -> None:\n    assert val == 1\n", encoding="utf-8"
    )

    gaps = find_untested_modules([src], [test_b], [tests])
    assert len(gaps) == 1
    assert "a/pkg/utils.py" in gaps[0]


def test_find_untested_modules_picks_deepest_test_root(tmp_path: Path) -> None:
    """When test_roots overlap, choose the deepest matching root instead of the outer root."""
    src = tmp_path / "src"
    src.mkdir()
    (src / "mod.py").write_text("x = 1\n", encoding="utf-8")

    outer_tests = tmp_path / "tests"
    inner_tests = outer_tests / "unit"
    inner_tests.mkdir(parents=True)
    test_mod = inner_tests / "test_mod.py"
    test_mod.write_text(
        "def test_ok(val: int = 1) -> None:\n    assert val == 1\n", encoding="utf-8"
    )

    gaps = find_untested_modules([src], [test_mod], [outer_tests, inner_tests])
    assert gaps == []


def test_scan_test_file_scopes_aliases_per_function(tmp_path: Path) -> None:
    """Function-local time, sleep, and pytest aliases never leak across functions."""
    scoped = tmp_path / "test_scoped_aliases.py"
    scoped.write_text(
        "def test_before() -> None:\n"
        "    with pr(ValueError):\n"
        "        raise ValueError('x')\n\n"
        "def test_local_imports() -> None:\n"
        "    import time as clock\n"
        "    from time import sleep as snooze\n"
        "    from pytest import raises as pr\n"
        "    clock.sleep(0.1)\n"
        "    snooze(0.1)\n"
        "    with pr(ValueError):\n"
        "        raise ValueError('y')\n\n"
        "def test_after() -> None:\n"
        "    clock.sleep(0.1)\n"
        "    snooze(0.1)\n"
        "    with pr(ValueError):\n"
        "        raise ValueError('z')\n",
        encoding="utf-8",
    )
    findings = scan_test_file(scoped)
    joined = "\n".join(findings)
    assert "[TEST-ASSERT] 'test_before'" in joined
    assert "[TEST-ASSERT] 'test_after'" in joined
    assert "[TEST-ASSERT] 'test_local_imports'" not in joined
    flaky_lines = [f for f in findings if "[TEST-FLAKY]" in f]
    assert len(flaky_lines) == 2


def test_scan_test_file_pytest_alias_skip_param_importorskip_and_ellipsis(
    tmp_path: Path,
) -> None:
    """Detect pytest alias skips, pytest.param skip marks, importorskip, and except ...: ...."""
    skips = tmp_path / "test_alias_skips.py"
    skips.write_text(
        "import pytest as pt\n\n"
        "@pt.mark.skip(reason='later')\n"
        "@pt.mark.parametrize('x', [pt.param(1, marks=pt.mark.skip(reason='bad'))])\n"
        "def test_aliased(x: int) -> None:\n"
        "    pt.importorskip('nonexistent_mod')\n"
        "    try:\n"
        "        assert x == 1\n"
        "    except RuntimeError:\n"
        "        ...\n",
        encoding="utf-8",
    )
    findings = scan_test_file(skips)
    skip_hits = [f for f in findings if "[TEST-SKIP]" in f]
    assert len(skip_hits) == 3
    assert any("[TEST-SWALLOW]" in f for f in findings)


def test_scan_test_file_unittest_assertions_and_tautologies(tmp_path: Path) -> None:
    """Accept self.assert*/self.fail* and flag truthy/self-equal tautologies."""
    unittest_file = tmp_path / "test_unittest_style.py"
    unittest_file.write_text(
        "class TestSample:\n"
        "    def test_eq(self) -> None:\n"
        "        self.assertEqual(1, 2 - 1)\n\n"
        "    def test_fail(self) -> None:\n"
        "        self.fail('explicit')\n\n"
        "def test_tautologies(x: int = 1) -> None:\n"
        "    assert 1\n"
        '    assert "always truthy"\n'
        "    assert x == x\n"
        "    assert True is True\n",
        encoding="utf-8",
    )
    findings = scan_test_file(unittest_file)
    assert not any("[TEST-ASSERT]" in f for f in findings)
    tautologies = [f for f in findings if "[TEST-TAUTOLOGY]" in f]
    assert len(tautologies) == 4


def test_main_and_gap_check_support_suffix_test_files(tmp_path: Path) -> None:
    """*_test.py files are discovered by main() and satisfy find_untested_modules()."""
    src = tmp_path / "src"
    src.mkdir()
    (src / "gamma.py").write_text("z = 3\n", encoding="utf-8")

    tests = tmp_path / "tests"
    tests.mkdir()
    suffix_test = tests / "gamma_test.py"
    suffix_test.write_text(
        "def test_gamma(z: int = 3) -> None:\n    assert z == 3\n",
        encoding="utf-8",
    )

    assert find_untested_modules([src], [suffix_test], [tests]) == []
    assert main([str(tests), "--source", str(src), "--strict"]) == 0


__all__: list[str] = []
