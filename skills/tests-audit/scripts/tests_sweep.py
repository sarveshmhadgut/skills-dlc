#!/usr/bin/env python3
"""Read-only AST scanner for pytest quality, flakiness, and module coverage gaps."""

from __future__ import annotations

import argparse
import ast
import sys
from pathlib import Path

_SKIP_DECORATORS: set[str] = {"skip", "skipif", "xfail"}


def _is_pure_ref(node: ast.expr) -> bool:
    """Returns True for bare names and dotted attribute chains without calls."""
    if isinstance(node, ast.Name):
        return True
    if isinstance(node, ast.Attribute):
        return _is_pure_ref(node.value)
    return False


def _is_tautology(test: ast.expr) -> bool:
    """Returns True for constant-truthy or trivially self-equal assertions."""
    if isinstance(test, ast.Constant):
        return bool(test.value)
    if (
        isinstance(test, ast.UnaryOp)
        and isinstance(test.op, ast.Not)
        and isinstance(test.operand, ast.Constant)
    ):
        return not bool(test.operand.value)
    if (
        isinstance(test, ast.Compare)
        and len(test.ops) == 1
        and len(test.comparators) == 1
    ):
        op = test.ops[0]
        left = test.left
        right = test.comparators[0]
        if isinstance(op, ast.Eq):
            if isinstance(left, ast.Constant) and isinstance(right, ast.Constant):
                return bool(left.value == right.value)
            if _is_pure_ref(left) and _is_pure_ref(right):
                return ast.dump(left) == ast.dump(right)
        elif isinstance(op, ast.Is):
            if isinstance(left, ast.Constant) and isinstance(right, ast.Constant):
                return left.value is right.value
            if _is_pure_ref(left) and _is_pure_ref(right):
                return ast.dump(left) == ast.dump(right)
    return False


def _has_skip_mark(
    expr: ast.expr,
    pytest_aliases: set[str] | None = None,
    mark_aliases: set[str] | None = None,
) -> bool:
    """Returns True if a marks= argument contains a skip/skipif/xfail mark."""
    if isinstance(expr, (ast.List, ast.Tuple)):
        return any(
            _has_skip_mark(elt, pytest_aliases, mark_aliases) for elt in expr.elts
        )
    return _is_skip_decorator(expr, pytest_aliases, mark_aliases)


def _is_pytest_param_with_skip(
    node: ast.Call,
    pytest_aliases: set[str] | None = None,
    mark_aliases: set[str] | None = None,
) -> bool:
    """Returns True for pytest.param(..., marks=pytest.mark.skip(...)) calls."""
    pt_names = pytest_aliases if pytest_aliases is not None else {"pytest"}
    if (
        isinstance(node.func, ast.Attribute)
        and node.func.attr == "param"
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id in pt_names
    ):
        return any(
            kw.arg == "marks" and _has_skip_mark(kw.value, pytest_aliases, mark_aliases)
            for kw in node.keywords
        )
    return False


def _is_skip_decorator(
    node: ast.expr,
    pytest_aliases: set[str] | None = None,
    mark_aliases: set[str] | None = None,
) -> bool:
    """Returns True for pytest.mark.skip/skipif/xfail, aliased marks, and skipping pytest.param."""
    pt_names = pytest_aliases if pytest_aliases is not None else {"pytest"}
    mk_names = mark_aliases if mark_aliases is not None else {"mark"}
    if isinstance(node, ast.Call) and _is_pytest_param_with_skip(
        node, pt_names, mk_names
    ):
        return True
    target = node.func if isinstance(node, ast.Call) else node
    if isinstance(target, ast.Name):
        return target.id in _SKIP_DECORATORS
    if isinstance(target, ast.Attribute) and target.attr in _SKIP_DECORATORS:
        owner = target.value
        if isinstance(owner, ast.Name) and owner.id in mk_names:
            return True
        if (
            isinstance(owner, ast.Attribute)
            and owner.attr == "mark"
            and isinstance(owner.value, ast.Name)
            and owner.value.id in pt_names
        ):
            return True
    return False


def _is_assertion_call(
    node: ast.Call,
    pytest_assert_aliases: set[str] | None = None,
) -> bool:
    """Returns True for pytest.raises/warns, mock assert_*, and unittest self.assert*/fail* calls."""
    if isinstance(node.func, ast.Attribute):
        attr = node.func.attr
        if attr.startswith("assert_") or attr in {"raises", "warns", "fail"}:
            return True
        if (
            isinstance(node.func.value, ast.Name)
            and node.func.value.id == "self"
            and (
                (len(attr) > 6 and attr.startswith("assert") and attr[6].isupper())
                or attr.startswith("fail")
            )
        ):
            return True
    elif isinstance(node.func, ast.Name):
        if node.func.id == "fail":
            return True
        if pytest_assert_aliases and node.func.id in pytest_assert_aliases:
            return True
    return False


def _has_assertion(
    func: ast.FunctionDef | ast.AsyncFunctionDef,
    pytest_assert_aliases: set[str] | None = None,
) -> bool:
    """Returns True if a test function contains an assert, pytest.raises/warns, mock, or unittest assert."""
    for node in ast.walk(func):
        if isinstance(node, ast.Assert):
            return True
        if isinstance(node, ast.Call) and _is_assertion_call(
            node, pytest_assert_aliases
        ):
            return True
    return False


class _TestScope:
    """Lexical alias bindings for a single scope in a test module."""

    def __init__(
        self,
        is_class: bool = False,
        time_aliases: set[str] | None = None,
        sleep_aliases: set[str] | None = None,
        pytest_aliases: set[str] | None = None,
        pytest_assert_aliases: set[str] | None = None,
        mark_aliases: set[str] | None = None,
        skip_call_aliases: set[str] | None = None,
    ) -> None:
        self.is_class = is_class
        self.time_aliases: set[str] = (
            set(time_aliases) if time_aliases is not None else set()
        )
        self.sleep_aliases: set[str] = (
            set(sleep_aliases) if sleep_aliases is not None else set()
        )
        self.pytest_aliases: set[str] = (
            set(pytest_aliases) if pytest_aliases is not None else set()
        )
        self.pytest_assert_aliases: set[str] = (
            set(pytest_assert_aliases) if pytest_assert_aliases is not None else set()
        )
        self.mark_aliases: set[str] = (
            set(mark_aliases) if mark_aliases is not None else set()
        )
        self.skip_call_aliases: set[str] = (
            set(skip_call_aliases) if skip_call_aliases is not None else set()
        )

    def clone(self, is_class: bool = False) -> _TestScope:
        return _TestScope(
            is_class=is_class,
            time_aliases=self.time_aliases,
            sleep_aliases=self.sleep_aliases,
            pytest_aliases=self.pytest_aliases,
            pytest_assert_aliases=self.pytest_assert_aliases,
            mark_aliases=self.mark_aliases,
            skip_call_aliases=self.skip_call_aliases,
        )


class _TestFileAuditor(ast.NodeVisitor):
    """Per-scope AST auditor for pytest files."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.findings: list[str] = []
        self._scopes: list[_TestScope] = [
            _TestScope(time_aliases={"time"}, pytest_aliases={"pytest"})
        ]
        self._assert_stack: list[bool] = []
        self._class_depth: int = 0

    def _enclosing_non_class_scope(self) -> _TestScope:
        for scope in reversed(self._scopes):
            if not scope.is_class:
                return scope
        return self._scopes[0]

    def _mark_asserted(self) -> None:
        for idx in range(len(self._assert_stack)):
            self._assert_stack[idx] = True

    def visit_Import(self, node: ast.Import) -> None:
        scope = self._scopes[-1]
        for alias in node.names:
            bound = alias.asname or alias.name.split(".")[0]
            if alias.name == "time":
                scope.time_aliases.add(bound)
            elif alias.name == "pytest":
                scope.pytest_aliases.add(bound)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        scope = self._scopes[-1]
        if node.module == "time":
            for alias in node.names:
                if alias.name == "sleep":
                    scope.sleep_aliases.add(alias.asname or alias.name)
        elif node.module == "pytest":
            for alias in node.names:
                bound = alias.asname or alias.name
                if alias.name in {"raises", "warns"}:
                    scope.pytest_assert_aliases.add(bound)
                elif alias.name == "mark":
                    scope.mark_aliases.add(bound)
                elif alias.name in {"skip", "importorskip"}:
                    scope.skip_call_aliases.add(bound)

    def _is_test_scope_target(self) -> bool:
        return len(self._scopes) == 1 or (
            len(self._scopes) == 2
            and self._scopes[-1].is_class
            and self._class_depth > 0
        )

    def _visit_func(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        enclosing = self._enclosing_non_class_scope()
        is_test = node.name.startswith("test_") and self._is_test_scope_target()
        for dec in node.decorator_list:
            if is_test and _is_skip_decorator(
                dec, enclosing.pytest_aliases, enclosing.mark_aliases
            ):
                self.findings.append(
                    f"{self.path}:{node.lineno}: [TEST-SKIP] '{node.name}' uses '{ast.unparse(dec)}'."
                )
            else:
                self.visit(dec)
        for default in node.args.defaults:
            self.visit(default)
        for kw_default in node.args.kw_defaults:
            if kw_default is not None:
                self.visit(kw_default)

        self._scopes.append(enclosing.clone(is_class=False))
        if is_test:
            self._assert_stack.append(False)
        for stmt in node.body:
            self.visit(stmt)
        if is_test:
            has_assert = self._assert_stack.pop()
            if not has_assert:
                self.findings.append(
                    f"{self.path}:{node.lineno}: [TEST-ASSERT] '{node.name}' has no assertions."
                )
        self._scopes.pop()

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._visit_func(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._visit_func(node)

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        enclosing = self._enclosing_non_class_scope()
        is_test_cls = node.name.startswith("Test")
        for dec in node.decorator_list:
            if is_test_cls and _is_skip_decorator(
                dec, enclosing.pytest_aliases, enclosing.mark_aliases
            ):
                self.findings.append(
                    f"{self.path}:{node.lineno}: [TEST-SKIP] '{node.name}' uses '{ast.unparse(dec)}'."
                )
            else:
                self.visit(dec)
        for base in node.bases:
            self.visit(base)
        for kw in node.keywords:
            self.visit(kw)

        self._scopes.append(enclosing.clone(is_class=True))
        if is_test_cls:
            self._class_depth += 1
        for stmt in node.body:
            self.visit(stmt)
        if is_test_cls:
            self._class_depth -= 1
        self._scopes.pop()

    def visit_Assert(self, node: ast.Assert) -> None:
        self._mark_asserted()
        if _is_tautology(node.test):
            self.findings.append(
                f"{self.path}:{node.lineno}: [TEST-TAUTOLOGY] Constant assertion '{ast.unparse(node)}' proves nothing."
            )
        self.generic_visit(node)

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> None:
        if node.body:
            last = node.body[-1]
            if isinstance(last, ast.Pass):
                self.findings.append(
                    f"{self.path}:{node.lineno}: [TEST-SWALLOW] 'except ...: pass' hides failures."
                )
            elif (
                isinstance(last, ast.Expr)
                and isinstance(last.value, ast.Constant)
                and last.value.value is Ellipsis
            ):
                self.findings.append(
                    f"{self.path}:{node.lineno}: [TEST-SWALLOW] 'except ...: ...' hides failures."
                )
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        scope = self._scopes[-1]
        if _is_assertion_call(node, scope.pytest_assert_aliases):
            self._mark_asserted()
        if _is_pytest_param_with_skip(node, scope.pytest_aliases, scope.mark_aliases):
            self.findings.append(
                f"{self.path}:{node.lineno}: [TEST-SKIP] '{ast.unparse(node)}' skips coverage."
            )
        if (
            isinstance(node.func, ast.Attribute)
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id in scope.pytest_aliases
            and node.func.attr in {"skip", "xfail", "importorskip"}
        ):
            self.findings.append(
                f"{self.path}:{node.lineno}: [TEST-SKIP] Inline 'pytest.{node.func.attr}()' skips coverage."
            )
        elif (
            isinstance(node.func, ast.Name) and node.func.id in scope.skip_call_aliases
        ):
            self.findings.append(
                f"{self.path}:{node.lineno}: [TEST-SKIP] Inline '{node.func.id}()' skips coverage."
            )
        if (
            isinstance(node.func, ast.Attribute)
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id in scope.time_aliases
            and node.func.attr == "sleep"
        ) or (isinstance(node.func, ast.Name) and node.func.id in scope.sleep_aliases):
            self.findings.append(
                f"{self.path}:{node.lineno}: [TEST-FLAKY] 'time.sleep()' in unit test."
            )
        self.generic_visit(node)


def scan_test_file(path: Path) -> list[str]:
    """Scans a single pytest file for assertion, skip, sleep, and exception-swallowing issues."""
    try:
        source: str = path.read_text(encoding="utf-8")
        tree: ast.Module = ast.parse(source, filename=str(path))
    except (OSError, SyntaxError, UnicodeDecodeError) as exc:
        return [f"{path}:1: [PARSE] Could not parse test file: {exc}"]

    auditor = _TestFileAuditor(path)
    auditor.visit(tree)
    return auditor.findings


def _module_name_from_test(filename: str) -> str | None:
    """Maps test_<mod>.py or <mod>_test.py back to <mod>.py."""
    if filename.startswith("test_") and filename.endswith(".py"):
        return filename[5:]
    if filename.endswith("_test.py"):
        return f"{filename[:-8]}.py"
    return None


def find_untested_modules(
    source_dirs: list[Path],
    test_files: list[Path],
    test_roots: list[Path] | None = None,
) -> list[str]:
    """Reports non-trivial source modules whose root-relative path has no matching test_<stem>.py or <stem>_test.py file."""
    resolved_roots = [r.resolve() for r in (test_roots or []) if r.is_dir()]
    test_rel_keys: set[tuple[str, ...]] = set()
    test_flat_modules: set[str] = set()
    for tf in test_files:
        mod_name = _module_name_from_test(tf.name)
        if mod_name is None:
            continue
        test_flat_modules.add(mod_name)
        tf_resolved = tf.resolve()
        matching_roots = [r for r in resolved_roots if tf_resolved.is_relative_to(r)]
        matched_root = (
            max(matching_roots, key=lambda r: len(r.parts)) if matching_roots else None
        )
        if matched_root is not None:
            rel_parts = list(tf_resolved.relative_to(matched_root).parts)
            rel_parts[-1] = mod_name
            test_rel_keys.add(tuple(rel_parts))
        elif len(tf.parts) >= 2:
            parent_parts = [tf.parts[-2], mod_name]
            test_rel_keys.add(tuple(parent_parts))
        else:
            test_rel_keys.add((mod_name,))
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
                or py_file.name.endswith("_test.py")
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
                has_match = py_file.name in test_flat_modules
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
            for pattern in ("test_*.py", "*_test.py"):
                for tf in sorted(target.rglob(pattern)):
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
