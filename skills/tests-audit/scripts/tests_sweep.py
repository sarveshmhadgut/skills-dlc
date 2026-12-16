#!/usr/bin/env python3
"""Read-only AST scanner for pytest quality, flakiness, and module coverage gaps."""

from __future__ import annotations

import argparse
import ast
import sys
from pathlib import Path


def _has_assertion(func: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    """Returns True if a test function contains an assert, pytest.raises, or mock assert_* call."""
    for node in ast.walk(func):
        if isinstance(node, ast.Assert):
            return True
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Attribute):
                attr = node.func.attr
                if attr.startswith("assert_") or attr in {"raises", "warns", "fail"}:
                    return True
            elif isinstance(node.func, ast.Name) and node.func.id == "fail":
                return True
    return False


def scan_test_file(path: Path) -> list[str]:
    """Scans a single pytest file for assertion, skip, sleep, and exception-swallowing issues."""
    try:
        source: str = path.read_text(encoding="utf-8")
        tree: ast.Module = ast.parse(source, filename=str(path))
    except (OSError, SyntaxError, UnicodeDecodeError) as exc:
        return [f"{path}:1: [PARSE] Could not parse test file: {exc}"]

    findings: list[str] = []

    for node in ast.walk(tree):
        if isinstance(
            node, (ast.FunctionDef, ast.AsyncFunctionDef)
        ) and node.name.startswith("test_"):
            if not _has_assertion(node):
                findings.append(
                    f"{path}:{node.lineno}: [TEST-ASSERT] '{node.name}' has no assertions."
                )

            for dec in node.decorator_list:
                dec_src = ast.unparse(dec)
                if "skip" in dec_src or "xfail" in dec_src:
                    findings.append(
                        f"{path}:{node.lineno}: [TEST-SKIP] '{node.name}' uses '{dec_src}'."
                    )

        if (
            isinstance(node, ast.Assert)
            and isinstance(node.test, ast.Constant)
            and node.test.value is True
        ):
            findings.append(
                f"{path}:{node.lineno}: [TEST-TAUTOLOGY] 'assert True' proves nothing."
            )

        if (
            isinstance(node, ast.ExceptHandler)
            and len(node.body) == 1
            and isinstance(node.body[0], ast.Pass)
        ):
            findings.append(
                f"{path}:{node.lineno}: [TEST-SWALLOW] 'except ...: pass' hides failures."
            )

        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id == "time"
            and node.func.attr == "sleep"
        ):
            findings.append(
                f"{path}:{node.lineno}: [TEST-FLAKY] 'time.sleep()' in unit test."
            )

    return findings


def find_untested_modules(source_dirs: list[Path], test_files: list[Path]) -> list[str]:
    """Reports non-trivial source modules whose stem has no matching test_<stem>.py file."""
    test_names: set[str] = {p.name for p in test_files}
    gaps: list[str] = []
    for src_dir in source_dirs:
        if not src_dir.exists():
            continue
        for py_file in sorted(src_dir.rglob("*.py")):
            if "__pycache__" in py_file.parts or py_file.name == "__init__.py":
                continue
            expected = f"test_{py_file.name}"
            if expected not in test_names:
                gaps.append(f"{py_file}:1: [TEST-GAP] No dedicated '{expected}' found.")
    return gaps


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for read-only pytest suite audit sweep."""
    parser = argparse.ArgumentParser(
        description="Read-only pytest quality & coverage-gap sweep."
    )
    parser.add_argument(
        "tests_dir", nargs="?", default="tests", help="Tests directory to scan."
    )
    parser.add_argument(
        "--source",
        nargs="*",
        default=[],
        help="Source directories to check for test_<module>.py.",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit with code 1 if any findings are reported.",
    )
    args = parser.parse_args(argv)

    tests_root = Path(args.tests_dir)
    test_files: list[Path] = (
        sorted(tests_root.rglob("test_*.py")) if tests_root.exists() else []
    )
    findings: list[str] = []
    for tf in test_files:
        if "__pycache__" in tf.parts:
            continue
        findings.extend(scan_test_file(tf))

    if args.source:
        findings.extend(
            find_untested_modules([Path(s) for s in args.source], test_files)
        )

    for line in findings:
        print(line)
    print(f"Scanned {len(test_files)} test file(s); {len(findings)} finding(s).")
    return 1 if (args.strict and findings) else 0


if __name__ == "__main__":
    sys.exit(main())


__all__: list[str] = ["find_untested_modules", "main", "scan_test_file"]
