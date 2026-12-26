#!/usr/bin/env python3
"""Read-only AST scanner for pytest quality, flakiness, and module coverage gaps."""

from __future__ import annotations

import argparse
import ast
import sys
from pathlib import Path

_SKIP_DECORATORS: set[str] = {"skip", "skipif", "xfail"}


def _is_skip_decorator(node: ast.expr) -> bool:
    """Returns True for pytest.mark.skip/skipif/xfail and aliased mark decorators."""
    target = node.func if isinstance(node, ast.Call) else node
    if isinstance(target, ast.Name):
        return target.id in _SKIP_DECORATORS
    if isinstance(target, ast.Attribute) and target.attr in _SKIP_DECORATORS:
        owner = target.value
        if isinstance(owner, ast.Name) and owner.id == "mark":
            return True
        if (
            isinstance(owner, ast.Attribute)
            and owner.attr == "mark"
            and isinstance(owner.value, ast.Name)
            and owner.value.id == "pytest"
        ):
            return True
    return False


def _has_assertion(
    func: ast.FunctionDef | ast.AsyncFunctionDef,
    pytest_assert_aliases: set[str] | None = None,
) -> bool:
    """Returns True if a test function contains an assert, pytest.raises/warns, or mock assert_* call."""
    for node in ast.walk(func):
        if isinstance(node, ast.Assert):
            return True
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Attribute):
                attr = node.func.attr
                if attr.startswith("assert_") or attr in {"raises", "warns", "fail"}:
                    return True
            elif isinstance(node.func, ast.Name):
                if node.func.id == "fail":
                    return True
                if pytest_assert_aliases and node.func.id in pytest_assert_aliases:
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

    sleep_aliases: set[str] = set()
    time_aliases: set[str] = {"time"}
    pytest_assert_aliases: set[str] = set()

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name == "time" and alias.asname:
                    time_aliases.add(alias.asname)
        elif isinstance(node, ast.ImportFrom):
            if node.module == "time":
                for alias in node.names:
                    if alias.name == "sleep":
                        sleep_aliases.add(alias.asname or alias.name)
            elif node.module == "pytest":
                for alias in node.names:
                    if alias.name in {"raises", "warns"}:
                        pytest_assert_aliases.add(alias.asname or alias.name)

    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name.startswith("Test"):
            for dec in node.decorator_list:
                if _is_skip_decorator(dec):
                    findings.append(
                        f"{path}:{node.lineno}: [TEST-SKIP] '{node.name}' uses '{ast.unparse(dec)}'."
                    )
            for item in node.body:
                if isinstance(
                    item, (ast.FunctionDef, ast.AsyncFunctionDef)
                ) and item.name.startswith("test_"):
                    if not _has_assertion(item, pytest_assert_aliases):
                        findings.append(
                            f"{path}:{item.lineno}: [TEST-ASSERT] '{item.name}' has no assertions."
                        )
                    for dec in item.decorator_list:
                        if _is_skip_decorator(dec):
                            findings.append(
                                f"{path}:{item.lineno}: [TEST-SKIP] '{item.name}' uses '{ast.unparse(dec)}'."
                            )

        if isinstance(node, ast.Assert) and (
            (isinstance(node.test, ast.Constant) and node.test.value is True)
            or (
                isinstance(node.test, ast.UnaryOp)
                and isinstance(node.test.op, ast.Not)
                and isinstance(node.test.operand, ast.Constant)
                and node.test.operand.value is False
            )
            or (
                isinstance(node.test, ast.Compare)
                and len(node.test.ops) == 1
                and isinstance(node.test.ops[0], ast.Eq)
                and len(node.test.comparators) == 1
                and isinstance(node.test.left, ast.Constant)
                and isinstance(node.test.comparators[0], ast.Constant)
                and node.test.left.value == node.test.comparators[0].value
            )
        ):
            findings.append(
                f"{path}:{node.lineno}: [TEST-TAUTOLOGY] Constant assertion '{ast.unparse(node)}' proves nothing."
            )

        if (
            isinstance(node, ast.ExceptHandler)
            and node.body
            and isinstance(node.body[-1], ast.Pass)
        ):
            findings.append(
                f"{path}:{node.lineno}: [TEST-SWALLOW] 'except ...: pass' hides failures."
            )

        if isinstance(node, ast.Call):
            if (
                isinstance(node.func, ast.Attribute)
                and isinstance(node.func.value, ast.Name)
                and node.func.value.id == "pytest"
                and node.func.attr in {"skip", "xfail"}
            ):
                findings.append(
                    f"{path}:{node.lineno}: [TEST-SKIP] Inline 'pytest.{node.func.attr}()' skips coverage."
                )
            if (
                isinstance(node.func, ast.Attribute)
                and isinstance(node.func.value, ast.Name)
                and node.func.value.id in time_aliases
                and node.func.attr == "sleep"
            ) or (isinstance(node.func, ast.Name) and node.func.id in sleep_aliases):
                findings.append(
                    f"{path}:{node.lineno}: [TEST-FLAKY] 'time.sleep()' in unit test."
                )

    for stmt in tree.body:
        if isinstance(
            stmt, (ast.FunctionDef, ast.AsyncFunctionDef)
        ) and stmt.name.startswith("test_"):
            if not _has_assertion(stmt, pytest_assert_aliases):
                findings.append(
                    f"{path}:{stmt.lineno}: [TEST-ASSERT] '{stmt.name}' has no assertions."
                )
            for dec in stmt.decorator_list:
                if _is_skip_decorator(dec):
                    findings.append(
                        f"{path}:{stmt.lineno}: [TEST-SKIP] '{stmt.name}' uses '{ast.unparse(dec)}'."
                    )

    return findings


def find_untested_modules(
    source_dirs: list[Path],
    test_files: list[Path],
    test_roots: list[Path] | None = None,
) -> list[str]:
    """Reports non-trivial source modules whose root-relative path has no matching test_<stem>.py file."""
    resolved_roots = [r.resolve() for r in (test_roots or []) if r.is_dir()]
    test_rel_keys: set[tuple[str, ...]] = set()
    test_flat_names: set[str] = {p.name for p in test_files}
    for tf in test_files:
        if not tf.name.startswith("test_"):
            continue
        tf_resolved = tf.resolve()
        matching_roots = [r for r in resolved_roots if tf_resolved.is_relative_to(r)]
        matched_root = (
            max(matching_roots, key=lambda r: len(r.parts)) if matching_roots else None
        )
        if matched_root is not None:
            rel_parts = list(tf_resolved.relative_to(matched_root).parts)
            rel_parts[-1] = tf.name[5:]
            test_rel_keys.add(tuple(rel_parts))
        elif len(tf.parts) >= 2:
            parent_parts = [tf.parts[-2], tf.name[5:]]
            test_rel_keys.add(tuple(parent_parts))
        else:
            test_rel_keys.add((tf.name[5:],))
    gaps: list[str] = []
    for src_dir in source_dirs:
        if not src_dir.exists():
            continue
        src_resolved = src_dir.resolve()
        for py_file in sorted(src_dir.rglob("*.py")):
            if (
                "__pycache__" in py_file.parts
                or py_file.name == "__init__.py"
                or py_file.name.startswith("test_")
                or py_file.name == "conftest.py"
            ):
                continue
            py_resolved = py_file.resolve()
            if not py_resolved.is_relative_to(src_resolved):
                continue
            expected = f"test_{py_file.name}"
            rel = py_resolved.relative_to(src_resolved)
            if len(rel.parts) >= 2:
                has_match = tuple(rel.parts) in test_rel_keys or (
                    not resolved_roots
                    and (rel.parts[-2], rel.parts[-1]) in test_rel_keys
                )
            elif resolved_roots:
                has_match = tuple(rel.parts) in test_rel_keys
            else:
                has_match = expected in test_flat_names
            if not has_match:
                gaps.append(f"{py_file}:1: [TEST-GAP] No dedicated '{expected}' found.")
    return gaps


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for read-only pytest suite audit sweep."""
    parser = argparse.ArgumentParser(
        description="Read-only pytest quality & coverage-gap sweep."
    )
    parser.add_argument(
        "tests_dir",
        nargs="*",
        default=["tests"],
        help="Tests directories to scan.",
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

    missing: list[str] = [
        raw for raw in [*args.tests_dir, *args.source] if not Path(raw).exists()
    ]
    if missing:
        for raw in missing:
            print(f"error: target path does not exist: {raw}", file=sys.stderr)
        return 1

    seen_tests: set[Path] = set()
    for raw_dir in args.tests_dir:
        target = Path(raw_dir)
        if target.is_file():
            if "__pycache__" not in target.parts:
                seen_tests.add(target)
        elif target.is_dir():
            for tf in sorted(target.rglob("test_*.py")):
                if "__pycache__" not in tf.parts:
                    seen_tests.add(tf)
    test_files: list[Path] = sorted(seen_tests)
    findings: list[str] = []
    for tf in test_files:
        findings.extend(scan_test_file(tf))

    if args.source:
        findings.extend(
            find_untested_modules(
                [Path(s) for s in args.source],
                test_files,
                [Path(d) for d in args.tests_dir],
            )
        )

    for line in findings:
        print(line)
    print(f"Scanned {len(test_files)} test file(s); {len(findings)} finding(s).")
    return 1 if (args.strict and findings) else 0


if __name__ == "__main__":
    sys.exit(main())


__all__: list[str] = ["find_untested_modules", "main", "scan_test_file"]
