#!/usr/bin/env python3
"""Read-only AST and pattern sweep for Python codebase audits."""

from __future__ import annotations

import argparse
import ast
import sys
from pathlib import Path

_PROTECTED_DICTS: set[str] = {
    "PARAMS_CONFIGS",
    "PROMPTS_CONFIGS",
    "config",
    "configurable",
    "params",
    "state",
}
_LEGACY_TYPING: set[str] = {"Dict", "List", "Optional", "Set", "Tuple", "Union"}
_DANGEROUS_CALLS: set[str] = {"eval", "exec"}


def _is_store_target(node: ast.Subscript, parents: dict[int, ast.AST]) -> bool:
    """Returns True when a Subscript node is the target of an assignment or deletion."""
    return isinstance(getattr(node, "ctx", None), (ast.Store, ast.Del)) or isinstance(
        parents.get(id(node)),
        (ast.Assign, ast.AugAssign, ast.AnnAssign, ast.Delete),
    )


def _call_name(node: ast.Call) -> str:
    """Extracts a dotted call name from an ast.Call node."""
    func = node.func
    if isinstance(func, ast.Name):
        return func.id
    if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
        return f"{func.value.id}.{func.attr}"
    return ""


def _extract_all_strings(node: ast.AST) -> list[str] | None:
    """Extracts string elements from an __all__ assignment value if it is a literal list/tuple."""
    if not isinstance(node, (ast.List, ast.Tuple)):
        return None
    items: list[str] = []
    for elt in node.elts:
        if not (isinstance(elt, ast.Constant) and isinstance(elt.value, str)):
            return None
        items.append(elt.value)
    return items


def _check_init_hygiene(path: Path, tree: ast.Module) -> list[str]:
    """Checks __init__.py for module docstring, sorted __all__, and no eager imports under app/."""
    findings: list[str] = []
    if not ast.get_docstring(tree):
        findings.append(
            f"{path}:1: [INIT-HYGIENE] Missing module docstring in __init__.py."
        )

    is_app_init: bool = "app" in path.parts
    for stmt in tree.body:
        if (
            is_app_init
            and isinstance(stmt, ast.Import)
            or is_app_init
            and isinstance(stmt, ast.ImportFrom)
            and stmt.module != "__future__"
        ):
            findings.append(
                f"{path}:{stmt.lineno}: [INIT-HYGIENE] Eager import in app __init__.py; keep limited to docstring and __all__."
            )
        value: ast.AST | None = None
        if (
            isinstance(stmt, ast.Assign)
            and any(isinstance(t, ast.Name) and t.id == "__all__" for t in stmt.targets)
            or isinstance(stmt, ast.AnnAssign)
            and isinstance(stmt.target, ast.Name)
            and stmt.target.id == "__all__"
        ):
            value = stmt.value
        if value is not None:
            names = _extract_all_strings(value)
            if names is not None and names != sorted(names):
                findings.append(
                    f"{path}:{stmt.lineno}: [INIT-HYGIENE] __all__ in __init__.py is not sorted alphabetically."
                )

    return findings


def scan_file(path: Path) -> list[str]:
    """Scans a single Python file and returns formatted finding lines."""
    findings: list[str] = []
    try:
        source: str = path.read_text(encoding="utf-8")
        tree: ast.Module = ast.parse(source, filename=str(path))
    except (OSError, SyntaxError, UnicodeDecodeError) as exc:
        return [f"{path}:1: [PARSE] Could not parse file: {exc}"]

    parents: dict[int, ast.AST] = {}
    for parent in ast.walk(tree):
        for child in ast.iter_child_nodes(parent):
            parents[id(child)] = parent

    has_all: bool = False
    last_stmt_is_all: bool = False
    if tree.body:
        last_stmt = tree.body[-1]
        if isinstance(last_stmt, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id == "__all__" for t in last_stmt.targets
        ):
            last_stmt_is_all = True
        elif isinstance(last_stmt, ast.AnnAssign) and isinstance(
            last_stmt.target, ast.Name
        ):
            last_stmt_is_all = last_stmt.target.id == "__all__"

    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.level > 0:
            findings.append(
                f"{path}:{node.lineno}: [IMPORT] Relative import detected (use package-root imports)."
            )

        if isinstance(node, ast.Import):
            for alias in node.names:
                if (
                    alias.name == "logging"
                    and path.name != "logger.py"
                    and "logger" not in path.parts
                ):
                    findings.append(
                        f"{path}:{node.lineno}: [LOGGING] Direct 'import logging'; use project logger."
                    )

        if isinstance(node, ast.ImportFrom) and node.module == "typing":
            for alias in node.names:
                if alias.name in _LEGACY_TYPING:
                    findings.append(
                        f"{path}:{node.lineno}: [TYPING] Legacy typing.{alias.name}; use Python 3.14+ native syntax."
                    )

        if (
            isinstance(node, ast.Subscript)
            and isinstance(node.value, ast.Name)
            and node.value.id in _PROTECTED_DICTS
            and not _is_store_target(node, parents)
        ):
            findings.append(
                f"{path}:{node.lineno}: [DEFENSIVE] Raw subscript '{node.value.id}[...]'; prefer .get()."
            )

        if (
            isinstance(node, ast.Name)
            and node.id == "__all__"
            and isinstance(node.ctx, ast.Store)
        ):
            has_all = True

        if isinstance(node, ast.Call):
            name = _call_name(node)
            if name in _DANGEROUS_CALLS or name == "pickle.loads":
                findings.append(
                    f"{path}:{node.lineno}: [SECURITY] Dangerous call '{name}()'."
                )
            elif name == "yaml.load":
                has_safe = any(
                    kw.arg == "Loader"
                    and isinstance(kw.value, ast.Attribute)
                    and kw.value.attr == "SafeLoader"
                    for kw in node.keywords
                )
                if not has_safe:
                    findings.append(
                        f"{path}:{node.lineno}: [SECURITY] Unsafe yaml.load(); use yaml.safe_load()."
                    )
            elif name.startswith("subprocess.") and any(
                kw.arg == "shell"
                and isinstance(kw.value, ast.Constant)
                and kw.value.value is True
                for kw in node.keywords
            ):
                findings.append(
                    f"{path}:{node.lineno}: [SECURITY] subprocess call with shell=True."
                )

    if not has_all:
        findings.append(f"{path}:1: [EXPORTS] Missing __all__ declaration.")
    elif not last_stmt_is_all:
        findings.append(
            f"{path}:1: [EXPORTS] __all__ is not the final top-level statement."
        )

    if path.name == "__init__.py":
        findings.extend(_check_init_hygiene(path, tree))

    return findings


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for read-only codebase audit sweep."""
    parser = argparse.ArgumentParser(
        description="Read-only Python convention & security sweep."
    )
    parser.add_argument(
        "targets",
        nargs="*",
        default=["app", "src"],
        help="Directories or files to scan.",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit with code 1 if any findings are reported.",
    )
    args = parser.parse_args(argv)

    all_findings: list[str] = []
    scanned: int = 0
    for target_str in args.targets:
        target = Path(target_str)
        if not target.exists():
            continue
        files = [target] if target.is_file() else sorted(target.rglob("*.py"))
        for py_file in files:
            if "__pycache__" in py_file.parts or ".venv" in py_file.parts:
                continue
            scanned += 1
            all_findings.extend(scan_file(py_file))

    for line in all_findings:
        print(line)
    print(f"Scanned {scanned} Python files; {len(all_findings)} finding(s).")
    return 1 if (args.strict and all_findings) else 0


if __name__ == "__main__":
    sys.exit(main())


__all__: list[str] = ["main", "scan_file"]
