"""Unit tests for the py-audit read-only AST/pattern sweep."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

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
        "    yaml." + 'load("a: 1")\n'
        "    sub" + 'process.run("echo hi", sh' + "ell=True)\n"
        "    ev" + 'al("1+1")\n'
        '    return state["k"]\n',
        encoding="utf-8",
    )
    findings = scan_file(bad)
    tags = "\n".join(findings)
    assert "[LOGGING]" in tags
    assert "[TYPING]" in tags
    assert "[IMPORT]" in tags
    assert "[SECURITY] Unsafe YAML loader call" in tags
    assert "[SECURITY] subprocess call with shell=True" in tags
    assert "[SECURITY] Dangerous call 'ev" + "al()'" in tags
    assert "[DEFENSIVE]" in tags
    assert "[EXPORTS]" in tags


def test_scan_file_allows_subscript_assignment_and_safe_yaml(tmp_path: Path) -> None:
    """Assignment targets on protected dicts and safe YAML loader calls are allowed."""
    ok = tmp_path / "ok.py"
    ok.write_text(
        "import yaml\n\n"
        "def update(configurable: dict[str, str]) -> object:\n"
        '    configurable["mode"] = "online"\n'
        "    return yaml." + 'load("a: 1", Loader=yaml.SafeLoader)\n\n\n'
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


def test_scan_file_flags_rhs_protected_subscripts(tmp_path: Path) -> None:
    """Raw protected-dict subscripts on the RHS of assignments, annotations, and aug-assigns are flagged."""
    rhs = tmp_path / "rhs.py"
    rhs.write_text(
        "def update(config: dict[str, str], state: dict[str, int]) -> None:\n"
        '    x = config["k"]\n'
        '    y: int = state["k"]\n'
        '    x += config["k"]\n'
        '    config["lhs"] = "ok"\n'
        '    del state["lhs"]\n'
        "    _ = x + y\n\n\n"
        '__all__: list[str] = ["update"]\n',
        encoding="utf-8",
    )
    defensive = [f for f in scan_file(rhs) if "[DEFENSIVE]" in f]
    assert len(defensive) == 3


def test_scan_file_flags_all_not_at_module_bottom(tmp_path: Path) -> None:
    """__all__ declarations followed by other top-level statements are flagged."""
    module = tmp_path / "unordered_all.py"
    module.write_text(
        '__all__: list[str] = ["later"]\n\ndef later() -> int:\n    return 1\n',
        encoding="utf-8",
    )
    tags = "\n".join(scan_file(module))
    assert "__all__ is not the final top-level statement" in tags


def test_scan_file_parse_and_read_errors(tmp_path: Path) -> None:
    """Invalid Python and non-UTF-8 files return [PARSE] findings instead of raising."""
    syntax_bad = tmp_path / "syntax_bad.py"
    syntax_bad.write_text("def broken(:\n", encoding="utf-8")
    assert "[PARSE] Could not parse file" in "\n".join(scan_file(syntax_bad))

    binary_bad = tmp_path / "binary_bad.py"
    binary_bad.write_bytes(b"\xff\xfe\x00")
    assert "[PARSE] Could not parse file" in "\n".join(scan_file(binary_bad))


def test_main_missing_target_exits_nonzero(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Missing target paths report an error to stderr and return 1."""
    missing = tmp_path / "does_not_exist"
    assert main([str(missing), "--strict"]) == 1
    captured = capsys.readouterr()
    assert str(missing) in captured.err


def test_scan_file_ignores_non_subprocess_run_and_scopes_aliases(
    tmp_path: Path,
) -> None:
    """Non-subprocess foo.run(shell=True) is allowed; cross-scope alias does not mask unsafe YAML."""
    ok = tmp_path / "runner.py"
    ok.write_text(
        "class Runner:\n"
        "    def run(self, shell: bool = False) -> bool:\n"
        "        return shell\n\n"
        "r = Runner()\n"
        "r.run(shell=True)\n\n"
        '__all__: list[str] = ["Runner", "r"]\n',
        encoding="utf-8",
    )
    assert scan_file(ok) == []

    scoped = tmp_path / "scoped.py"
    scoped.write_text(
        "import yaml\n\n"
        "def a() -> object:\n"
        "    return yaml." + 'load("x: 1", Loader=SL)\n\n'
        "def b() -> None:\n"
        "    from yaml import SafeLoader as SL\n"
        "    _ = SL\n\n"
        '__all__: list[str] = ["a", "b"]\n',
        encoding="utf-8",
    )
    assert "[SECURITY] Unsafe YAML loader call" in "\n".join(scan_file(scoped))


def test_scoped_auditor_catches_walrus_branch_augassign_and_param_shadow(
    tmp_path: Path,
) -> None:
    """Catch walrus, branch, class-scope, and augassign edges while respecting parameter shadowing."""
    walrus_file = tmp_path / "walrus.py"
    walrus_file.write_text(
        "def run_walrus(flag: bool) -> object:\n"
        "    if flag:\n"
        "        fn = ev" + "al\n"
        "    else:\n"
        "        fn = str\n"
        '    fn("1")\n'
        "    return (w := ev" + 'al)("2")\n\n'
        '__all__: list[str] = ["run_walrus"]\n',
        encoding="utf-8",
    )
    walrus_findings = "\n".join(scan_file(walrus_file))
    assert walrus_findings.count("Dangerous call") >= 2

    class_file = tmp_path / "cls.py"
    class_file.write_text(
        "import yaml\n\n"
        "class Holder:\n"
        "    L = yaml.SafeLoader\n"
        "    def load_data(self, raw: str) -> object:\n"
        "        L = yaml.SafeLoader\n"
        "        L += 'x'\n"
        "        return yaml." + "load(raw, Loader=L)\n\n"
        '__all__: list[str] = ["Holder"]\n',
        encoding="utf-8",
    )
    assert "[SECURITY] Unsafe YAML loader call" in "\n".join(scan_file(class_file))

    shadow_file = tmp_path / "shadow.py"
    shadow_file.write_text(
        "def helper(eval: object) -> object:\n"
        "    return eval\n\n"
        "def caller(run: object) -> object:\n"
        "    return run\n\n"
        '__all__: list[str] = ["helper", "caller"]\n',
        encoding="utf-8",
    )
    assert scan_file(shadow_file) == []


def test_scoped_auditor_dotted_import_default_shadow_try_else_walrus_and_getattr(
    tmp_path: Path,
) -> None:
    """Catch dotted import, default-arg shadow, try-else, walrus RHS, and aliased builtins getattr."""
    dotted = tmp_path / "dotted.py"
    dotted.write_text(
        "import os.path\n\n"
        "def run() -> int:\n"
        "    return os." + 'system("ls")\n\n'
        '__all__: list[str] = ["run"]\n',
        encoding="utf-8",
    )
    assert "[SECURITY] Dangerous call 'os." + "system()'" in "\n".join(
        scan_file(dotted)
    )

    default_shadow = tmp_path / "default_shadow.py"
    default_shadow.write_text(
        "def f(eval: object, x: object = ev" + 'al("1")) -> object:\n'
        "    return x\n\n"
        '__all__: list[str] = ["f"]\n',
        encoding="utf-8",
    )
    assert "[SECURITY] Dangerous call 'ev" + "al()'" in "\n".join(
        scan_file(default_shadow)
    )

    try_else = tmp_path / "try_else.py"
    try_else.write_text(
        "def g() -> object:\n"
        "    try:\n"
        "        fn = ev" + "al\n"
        "    except ValueError:\n"
        '        return fn("0")\n'
        "    else:\n"
        '        return fn("1")\n\n'
        '__all__: list[str] = ["g"]\n',
        encoding="utf-8",
    )
    try_else_findings = "\n".join(scan_file(try_else))
    assert try_else_findings.count("Dangerous call 'ev" + "al()'") == 2

    walrus_rhs = tmp_path / "walrus_rhs.py"
    walrus_rhs.write_text(
        "def h() -> object:\n"
        "    x = (y := ev" + "al)\n"
        "    _ = y\n"
        '    return x("1")\n\n'
        '__all__: list[str] = ["h"]\n',
        encoding="utf-8",
    )
    assert "[SECURITY] Dangerous call 'ev" + "al()'" in "\n".join(scan_file(walrus_rhs))

    builtins_getattr = tmp_path / "builtins_getattr.py"
    builtins_getattr.write_text(
        "import builtins as b\n\n"
        "def k() -> object:\n"
        '    return b.getattr(b, "ev" + "al")\n\n'
        '__all__: list[str] = ["k"]\n',
        encoding="utf-8",
    )
    assert "[SECURITY] Dynamic getattr(builtins, ...) lookup." in "\n".join(
        scan_file(builtins_getattr)
    )


def test_scoped_auditor_shadowing_lambda_loop_def_with_comp_and_trystar(
    tmp_path: Path,
) -> None:
    """Shadowed names in lambda, loop, def, class, with, comprehension, and try* do not false-positive."""
    shadowed = tmp_path / "shadowed.py"
    ev = "ev" + "al"
    shadowed.write_text(
        f"fn = lambda {ev}: {ev}('1')\n"
        f"def loop_fn(items: list[object]) -> None:\n"
        f"    for {ev} in items:\n"
        f"        {ev}('1')\n"
        f"    _ = [{ev}('1') for {ev} in items]\n"
        f"def with_fn(ctx: object) -> None:\n"
        f"    with ctx as {ev}:\n"
        f"        {ev}('1')\n"
        f"def def_outer() -> object:\n"
        f"    def {ev}(x: str) -> str:\n"
        f"        return x\n"
        f"    return {ev}('1')\n"
        f"def class_outer() -> object:\n"
        f"    class {ev}:\n"
        f"        pass\n"
        f"    return {ev}()\n"
        f"def trystar_fn() -> None:\n"
        f"    try:\n"
        f"        {ev} = str\n"
        f"        {ev}('1')\n"
        f"    except* ValueError:\n"
        f"        pass\n\n"
        '__all__: list[str] = ["class_outer", "def_outer", "fn", "loop_fn", "trystar_fn", "with_fn"]\n',
        encoding="utf-8",
    )
    assert scan_file(shadowed) == []


def test_scan_file_yaml_star_positional_loader_typing_and_exports(
    tmp_path: Path,
) -> None:
    """Flag yaml wildcard unsafe calls, bare __all__, augassign subscript, typing.*, and allow positional SafeLoader."""
    yaml_star = tmp_path / "yaml_star.py"
    yaml_star.write_text(
        "from yaml import *\n\n"
        "def bad_loads(raw: str) -> object:\n"
        "    load(raw)\n"
        "    unsafe_load(raw)\n"
        "    full_load(raw)\n"
        "    return load_all(raw)\n\n"
        '__all__: list[str] = ["bad_loads"]\n',
        encoding="utf-8",
    )
    yaml_tags = "\n".join(scan_file(yaml_star))
    assert "Unsafe YAML loader call" in yaml_tags
    assert "yaml." + "unsafe_load()" in yaml_tags
    assert "yaml." + "full_load()" in yaml_tags
    assert "yaml." + "load_all()" in yaml_tags

    pos_safe = tmp_path / "pos_safe.py"
    pos_safe.write_text(
        "import yaml\n\n"
        "def ok(raw: str) -> object:\n"
        "    return yaml." + "load(raw, yaml.SafeLoader)\n\n"
        '__all__: list[str] = ["ok"]\n',
        encoding="utf-8",
    )
    assert scan_file(pos_safe) == []

    bare_all = tmp_path / "bare_all.py"
    bare_all.write_text(
        "x: int = 1\n__all__: list[str]\n",
        encoding="utf-8",
    )
    assert "[EXPORTS] Missing __all__ declaration." in "\n".join(scan_file(bare_all))

    aug_sub = tmp_path / "aug_sub.py"
    aug_sub.write_text(
        "def bump(config: dict[str, int]) -> None:\n"
        '    config["n"] += 1\n\n'
        '__all__: list[str] = ["bump"]\n',
        encoding="utf-8",
    )
    assert "[DEFENSIVE]" in "\n".join(scan_file(aug_sub))

    typing_attr = tmp_path / "typing_attr.py"
    typing_attr.write_text(
        "import typing\n"
        "import typing as t\n\n"
        "def fn(a: typing.Optional[str], b: t.List[int]) -> None:\n"
        "    _ = (a, b)\n\n"
        '__all__: list[str] = ["fn"]\n',
        encoding="utf-8",
    )
    typing_findings = [f for f in scan_file(typing_attr) if "[TYPING]" in f]
    assert len(typing_findings) == 2


def test_main_skips_git_node_modules_and_symlinks(tmp_path: Path) -> None:
    """main() skips .git, node_modules, and symlinked .py files during directory scans."""
    good = tmp_path / "good.py"
    good.write_text('x: int = 1\n__all__: list[str] = ["x"]\n', encoding="utf-8")

    git_dir = tmp_path / ".git"
    git_dir.mkdir()
    (git_dir / "bad.py").write_text("y = 1\n", encoding="utf-8")

    nm_dir = tmp_path / "node_modules"
    nm_dir.mkdir()
    (nm_dir / "bad.py").write_text("y = 1\n", encoding="utf-8")

    outside = tmp_path.parent / f"{tmp_path.name}_outside.py"
    outside.write_text("z = 1\n", encoding="utf-8")
    try:
        (tmp_path / "link.py").symlink_to(outside)
        assert main([str(tmp_path), "--strict"]) == 0
    finally:
        outside.unlink(missing_ok=True)


__all__: list[str] = []
