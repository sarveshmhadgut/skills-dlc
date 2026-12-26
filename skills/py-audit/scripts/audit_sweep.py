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
_DANGEROUS_CALLS: set[str] = {
    "eval",
    "exec",
    "__import__",
    "builtins.eval",
    "builtins.exec",
    "importlib.import_module",
    "os.system",
    "os.popen",
    "pickle.load",
    "pickle.loads",
    "subprocess.getoutput",
    "subprocess.getstatusoutput",
    "yaml.unsafe_load",
    "yaml.unsafe_load_all",
    "yaml.full_load",
    "yaml.full_load_all",
    "yaml.load_all",
}
_YAML_UNSAFE_EXPORTS: tuple[str, ...] = (
    "load",
    "load_all",
    "full_load",
    "full_load_all",
    "unsafe_load",
    "unsafe_load_all",
)
_SKIP_DIRS: frozenset[str] = frozenset({"__pycache__", ".venv", ".git", "node_modules"})


def _is_store_target(node: ast.Subscript) -> bool:
    """Returns True when a Subscript node is the target of an assignment or deletion."""
    return isinstance(getattr(node, "ctx", None), (ast.Store, ast.Del))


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

    is_app_init: bool = len(path.parts) >= 2 and path.parts[-2] == "app"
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
        ) or (
            isinstance(stmt, ast.AnnAssign)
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


def _iter_target_names(target: ast.AST) -> list[str]:
    """Collect simple variable names bound by an assignment target (including unpacked)."""
    if isinstance(target, ast.Name):
        return [target.id]
    if isinstance(target, (ast.Tuple, ast.List)):
        names: list[str] = []
        for elt in target.elts:
            names.extend(_iter_target_names(elt))
        return names
    if isinstance(target, ast.Starred):
        return _iter_target_names(target.value)
    return []


class _ScopedAuditor(ast.NodeVisitor):
    """AST visitor resolving import aliases and rebindings per lexical scope."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.findings: list[str] = []
        # Each entry: (is_class_scope, bindings_map, globals_declared)
        self._scopes: list[tuple[bool, dict[str, set[str]], set[str]]] = [
            (False, {}, set())
        ]

    def _lookup_all(self, name: str) -> set[str]:
        _, current_map, current_globals = self._scopes[-1]
        if name in current_globals:
            return set(self._scopes[0][1].get(name, set()))
        if name in current_map:
            return set(current_map[name])
        for is_class, bindings, _ in reversed(self._scopes[:-1]):
            if is_class:
                continue
            if name in bindings:
                return set(bindings[name])
        return set()

    def _bind(self, name: str, resolved: str, replace: bool = True) -> None:
        _, bindings, globals_declared = self._scopes[-1]
        target_map = self._scopes[0][1] if name in globals_declared else bindings
        if replace:
            target_map[name] = {resolved}
        else:
            target_map.setdefault(name, set()).add(resolved)

    def _resolve_expr(self, expr: ast.AST) -> str:
        if isinstance(expr, ast.NamedExpr):
            return self._resolve_expr(expr.value)
        if isinstance(expr, ast.Name):
            candidates = self._lookup_all(expr.id)
            if len(candidates) == 1:
                return next(iter(candidates))
            if candidates:
                return next(
                    (c for c in candidates if c in _DANGEROUS_CALLS),
                    next(iter(candidates)),
                )
            return expr.id
        if isinstance(expr, ast.Attribute) and isinstance(expr.value, ast.Name):
            base_candidates = self._lookup_all(expr.value.id)
            base = (
                next(iter(base_candidates))
                if len(base_candidates) == 1
                else expr.value.id
            )
            return f"{base}.{expr.attr}"
        return "<rebound>"

    def _resolve_call_candidates(self, call_node: ast.Call) -> set[str]:
        func = call_node.func
        if isinstance(func, ast.NamedExpr):
            resolved = self._resolve_expr(func.value)
            self._bind(func.target.id, resolved)
            return {resolved}
        raw = _call_name(call_node)
        if not raw:
            return set()
        direct = self._lookup_all(raw)
        if direct:
            return direct
        if "." in raw:
            head, tail = raw.split(".", 1)
            head_candidates = self._lookup_all(head)
            if head_candidates:
                return {f"{base}.{tail}" for base in head_candidates}
        return {raw}

    def _is_trusted_yaml_safe_loader(self, expr: ast.expr) -> bool:
        if isinstance(expr, ast.Attribute) and isinstance(expr.value, ast.Name):
            owners = self._lookup_all(expr.value.id) or {expr.value.id}
            return owners == {"yaml"} and expr.attr == "SafeLoader"
        if isinstance(expr, ast.Name):
            candidates = self._lookup_all(expr.id)
            return candidates == {"yaml.SafeLoader"}
        return False

    def _visit_func(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        args = node.args
        for dec in node.decorator_list:
            self.visit(dec)
        for default in args.defaults:
            self.visit(default)
        for kw_default in args.kw_defaults:
            if kw_default is not None:
                self.visit(kw_default)
        self._bind(node.name, "<rebound>")
        self._scopes.append((False, {}, set()))
        all_params = [
            *args.posonlyargs,
            *args.args,
            *args.kwonlyargs,
            *([args.vararg] if args.vararg else []),
            *([args.kwarg] if args.kwarg else []),
        ]
        for param in all_params:
            self._bind(param.arg, "<param>")
        for tp in getattr(node, "type_params", ()):
            self.visit(tp)
        for param in all_params:
            if param.annotation is not None:
                self.visit(param.annotation)
        if node.returns is not None:
            self.visit(node.returns)
        for stmt in node.body:
            self.visit(stmt)
        self._scopes.pop()

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._visit_func(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._visit_func(node)

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        for dec in node.decorator_list:
            self.visit(dec)
        for base in node.bases:
            self.visit(base)
        for kw in node.keywords:
            self.visit(kw)
        self._bind(node.name, "<rebound>")
        self._scopes.append((True, {}, set()))
        for tp in getattr(node, "type_params", ()):
            self.visit(tp)
        for stmt in node.body:
            self.visit(stmt)
        self._scopes.pop()

    def visit_Lambda(self, node: ast.Lambda) -> None:
        args = node.args
        for default in args.defaults:
            self.visit(default)
        for kw_default in args.kw_defaults:
            if kw_default is not None:
                self.visit(kw_default)
        self._scopes.append((False, {}, set()))
        all_params = [
            *args.posonlyargs,
            *args.args,
            *args.kwonlyargs,
            *([args.vararg] if args.vararg else []),
            *([args.kwarg] if args.kwarg else []),
        ]
        for param in all_params:
            self._bind(param.arg, "<param>")
        self.visit(node.body)
        self._scopes.pop()

    def _visit_comprehension(
        self,
        generators: list[ast.comprehension],
        body_nodes: list[ast.expr],
    ) -> None:
        if generators:
            self.visit(generators[0].iter)
        self._scopes.append((False, {}, set()))
        for idx, gen in enumerate(generators):
            if idx > 0:
                self.visit(gen.iter)
            for name in _iter_target_names(gen.target):
                self._bind(name, "<param>")
            self.visit(gen.target)
            for if_expr in gen.ifs:
                self.visit(if_expr)
        for expr in body_nodes:
            self.visit(expr)
        self._scopes.pop()

    def visit_ListComp(self, node: ast.ListComp) -> None:
        self._visit_comprehension(node.generators, [node.elt])

    def visit_SetComp(self, node: ast.SetComp) -> None:
        self._visit_comprehension(node.generators, [node.elt])

    def visit_GeneratorExp(self, node: ast.GeneratorExp) -> None:
        self._visit_comprehension(node.generators, [node.elt])

    def visit_DictComp(self, node: ast.DictComp) -> None:
        self._visit_comprehension(node.generators, [node.key, node.value])

    def _visit_for(self, node: ast.For | ast.AsyncFor) -> None:
        self.visit(node.iter)
        is_class, bindings, globals_declared = self._scopes[-1]
        base_map = {k: set(v) for k, v in bindings.items()}
        base_globals = set(globals_declared)

        self._scopes[-1] = (
            is_class,
            {k: set(v) for k, v in base_map.items()},
            set(base_globals),
        )
        for name in _iter_target_names(node.target):
            self._bind(name, "<rebound>")
        self.visit(node.target)
        for stmt in node.body:
            self.visit(stmt)
        body_map = {k: set(v) for k, v in self._scopes[-1][1].items()}
        body_globals = set(self._scopes[-1][2])

        merged: dict[str, set[str]] = {k: set(v) for k, v in base_map.items()}
        for k, vals in body_map.items():
            merged.setdefault(k, set()).update(vals)
        merged_globals = base_globals | body_globals

        if node.orelse:
            self._scopes[-1] = (
                is_class,
                {k: set(v) for k, v in merged.items()},
                set(merged_globals),
            )
            for stmt in node.orelse:
                self.visit(stmt)
            for k, vals in self._scopes[-1][1].items():
                merged.setdefault(k, set()).update(vals)
            merged_globals |= self._scopes[-1][2]

        self._scopes[-1] = (is_class, merged, merged_globals)

    def visit_For(self, node: ast.For) -> None:
        self._visit_for(node)

    def visit_AsyncFor(self, node: ast.AsyncFor) -> None:
        self._visit_for(node)

    def _visit_with(self, node: ast.With | ast.AsyncWith) -> None:
        for item in node.items:
            self.visit(item.context_expr)
            if item.optional_vars is not None:
                for name in _iter_target_names(item.optional_vars):
                    self._bind(name, "<rebound>")
                self.visit(item.optional_vars)
        for stmt in node.body:
            self.visit(stmt)

    def visit_With(self, node: ast.With) -> None:
        self._visit_with(node)

    def visit_AsyncWith(self, node: ast.AsyncWith) -> None:
        self._visit_with(node)

    def visit_Global(self, node: ast.Global) -> None:
        self._scopes[-1][2].update(node.names)

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            bound = alias.asname or alias.name.split(".")[0]
            resolved = alias.name if alias.asname else alias.name.split(".")[0]
            self._bind(bound, resolved)
            if (
                alias.name == "logging"
                and self.path.name != "logger.py"
                and "logger" not in self.path.parts
            ):
                self.findings.append(
                    f"{self.path}:{node.lineno}: [LOGGING] Direct 'import logging'; use project logger."
                )

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        if node.level > 0:
            self.findings.append(
                f"{self.path}:{node.lineno}: [IMPORT] Relative import detected (use package-root imports)."
            )
        if (
            node.module == "logging"
            and self.path.name != "logger.py"
            and "logger" not in self.path.parts
        ):
            self.findings.append(
                f"{self.path}:{node.lineno}: [LOGGING] Direct 'from logging import ...'; use project logger."
            )
        if node.module == "typing":
            for alias in node.names:
                if alias.name in _LEGACY_TYPING:
                    self.findings.append(
                        f"{self.path}:{node.lineno}: [TYPING] Legacy typing.{alias.name}; use Python 3.14+ native syntax."
                    )
        if node.module:
            for alias in node.names:
                if alias.name == "*":
                    if node.module == "yaml":
                        for export in _YAML_UNSAFE_EXPORTS:
                            self._bind(export, f"yaml.{export}")
                else:
                    bound = alias.asname or alias.name
                    self._bind(bound, f"{node.module}.{alias.name}")

    def _visit_branched(self, branches: list[list[ast.stmt]]) -> None:
        _, bindings, globals_declared = self._scopes[-1]
        base_map = {k: set(v) for k, v in bindings.items()}
        merged: dict[str, set[str]] = {k: set(v) for k, v in base_map.items()}
        for body in branches:
            self._scopes[-1] = (
                self._scopes[-1][0],
                {k: set(v) for k, v in base_map.items()},
                set(globals_declared),
            )
            for stmt in body:
                self.visit(stmt)
            for k, vals in self._scopes[-1][1].items():
                merged.setdefault(k, set()).update(vals)
            globals_declared |= self._scopes[-1][2]
        self._scopes[-1] = (self._scopes[-1][0], merged, globals_declared)

    def visit_If(self, node: ast.If) -> None:
        self.visit(node.test)
        self._visit_branched([node.body, node.orelse])

    def _visit_try(self, node: ast.Try | ast.TryStar) -> None:
        is_class, bindings, globals_declared = self._scopes[-1]
        base_map = {k: set(v) for k, v in bindings.items()}
        base_globals = set(globals_declared)

        self._scopes[-1] = (
            is_class,
            {k: set(v) for k, v in base_map.items()},
            set(base_globals),
        )
        for stmt in node.body:
            self.visit(stmt)
        body_map = {k: set(v) for k, v in self._scopes[-1][1].items()}
        body_globals = set(self._scopes[-1][2])

        merged: dict[str, set[str]] = {k: set(v) for k, v in body_map.items()}
        merged_globals = base_globals | body_globals

        if node.orelse:
            self._scopes[-1] = (
                is_class,
                {k: set(v) for k, v in body_map.items()},
                set(body_globals),
            )
            for stmt in node.orelse:
                self.visit(stmt)
            for k, vals in self._scopes[-1][1].items():
                merged.setdefault(k, set()).update(vals)
            merged_globals |= self._scopes[-1][2]

        handler_base: dict[str, set[str]] = {k: set(v) for k, v in base_map.items()}
        for k, vals in body_map.items():
            handler_base.setdefault(k, set()).update(vals)
        handler_globals = base_globals | body_globals
        for handler in node.handlers:
            self._scopes[-1] = (
                is_class,
                {k: set(v) for k, v in handler_base.items()},
                set(handler_globals),
            )
            if handler.type is not None:
                self.visit(handler.type)
            if handler.name is not None:
                self._bind(handler.name, "<param>")
            for stmt in handler.body:
                self.visit(stmt)
            for k, vals in self._scopes[-1][1].items():
                merged.setdefault(k, set()).update(vals)
            merged_globals |= self._scopes[-1][2]

        self._scopes[-1] = (is_class, merged, merged_globals)
        for stmt in node.finalbody:
            self.visit(stmt)

    def visit_Try(self, node: ast.Try) -> None:
        self._visit_try(node)

    def visit_TryStar(self, node: ast.TryStar) -> None:
        self._visit_try(node)

    def visit_NamedExpr(self, node: ast.NamedExpr) -> None:
        self.visit(node.value)
        self._bind(node.target.id, self._resolve_expr(node.value))

    def visit_Assign(self, node: ast.Assign) -> None:
        self.visit(node.value)
        if isinstance(node.value, (ast.Tuple, ast.List)):
            rhs_items = [self._resolve_expr(elt) for elt in node.value.elts]
            for target in node.targets:
                if isinstance(target, (ast.Tuple, ast.List)) and len(
                    target.elts
                ) == len(rhs_items):
                    for t_elt, r_val in zip(target.elts, rhs_items, strict=True):
                        for name in _iter_target_names(t_elt):
                            self._bind(name, r_val)
                else:
                    for name in _iter_target_names(target):
                        self._bind(name, "<rebound>")
        else:
            resolved = self._resolve_expr(node.value)
            for target in node.targets:
                for name in _iter_target_names(target):
                    self._bind(name, resolved)
        for target in node.targets:
            self.visit(target)

    def visit_AnnAssign(self, node: ast.AnnAssign) -> None:
        if node.value is not None:
            self.visit(node.value)
            resolved = self._resolve_expr(node.value)
            for name in _iter_target_names(node.target):
                self._bind(name, resolved)
        self.visit(node.target)

    def visit_AugAssign(self, node: ast.AugAssign) -> None:
        self.visit(node.value)
        for name in _iter_target_names(node.target):
            self._bind(name, "<rebound>")
        if (
            isinstance(node.target, ast.Subscript)
            and isinstance(node.target.value, ast.Name)
            and node.target.value.id in _PROTECTED_DICTS
        ):
            self.findings.append(
                f"{self.path}:{node.target.lineno}: [DEFENSIVE] Raw subscript '{node.target.value.id}[...]'; prefer .get()."
            )
        self.visit(node.target)

    def visit_Attribute(self, node: ast.Attribute) -> None:
        if isinstance(node.value, ast.Name) and node.attr in _LEGACY_TYPING:
            owners = self._lookup_all(node.value.id)
            if "typing" in owners:
                self.findings.append(
                    f"{self.path}:{node.lineno}: [TYPING] Legacy typing.{node.attr}; use Python 3.14+ native syntax."
                )
        self.generic_visit(node)

    def visit_Subscript(self, node: ast.Subscript) -> None:
        if (
            isinstance(node.value, ast.Name)
            and node.value.id in _PROTECTED_DICTS
            and not _is_store_target(node)
        ):
            self.findings.append(
                f"{self.path}:{node.lineno}: [DEFENSIVE] Raw subscript '{node.value.id}[...]'; prefer .get()."
            )
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        candidates = self._resolve_call_candidates(node)
        dangerous_hit = next((c for c in candidates if c in _DANGEROUS_CALLS), None)
        if dangerous_hit is not None:
            self.findings.append(
                f"{self.path}:{node.lineno}: [SECURITY] Dangerous call '{dangerous_hit}()'."
            )
        elif (
            bool(candidates & {"getattr", "builtins.getattr"})
            and len(node.args) >= 1
            and isinstance(node.args[0], ast.Name)
            and (
                "builtins" in self._lookup_all(node.args[0].id)
                or node.args[0].id == "builtins"
            )
        ):
            self.findings.append(
                f"{self.path}:{node.lineno}: [SECURITY] Dynamic getattr(builtins, ...) lookup."
            )
        elif "yaml.load" in candidates:
            has_safe = any(
                kw.arg == "Loader" and self._is_trusted_yaml_safe_loader(kw.value)
                for kw in node.keywords
            ) or (
                len(node.args) >= 2
                and not any(kw.arg in ("Loader", None) for kw in node.keywords)
                and self._is_trusted_yaml_safe_loader(node.args[1])
            )
            if not has_safe:
                self.findings.append(
                    f"{self.path}:{node.lineno}: [SECURITY] Unsafe YAML loader call; use safe_load."
                )
        elif any(c.startswith("subprocess.") for c in candidates):
            has_unsafe_shell = any(
                kw.arg is None
                or (
                    kw.arg == "shell"
                    and not (
                        isinstance(kw.value, ast.Constant) and kw.value.value is False
                    )
                )
                for kw in node.keywords
            )
            if has_unsafe_shell:
                self.findings.append(
                    f"{self.path}:{node.lineno}: [SECURITY] subprocess call with shell=True or dynamic kwargs."
                )
        self.generic_visit(node)


def scan_file(path: Path) -> list[str]:
    """Scans a single Python file and returns formatted finding lines."""
    try:
        source: str = path.read_text(encoding="utf-8")
        tree: ast.Module = ast.parse(source, filename=str(path))
    except (OSError, SyntaxError, UnicodeDecodeError) as exc:
        return [f"{path}:1: [PARSE] Could not parse file: {exc}"]

    has_all: bool = False
    last_stmt_is_all: bool = False
    for stmt in tree.body:
        if (
            isinstance(stmt, ast.Assign)
            and any(isinstance(t, ast.Name) and t.id == "__all__" for t in stmt.targets)
        ) or (
            isinstance(stmt, ast.AnnAssign)
            and isinstance(stmt.target, ast.Name)
            and stmt.target.id == "__all__"
            and stmt.value is not None
        ):
            has_all = True

    if tree.body:
        last_stmt = tree.body[-1]
        if isinstance(last_stmt, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id == "__all__" for t in last_stmt.targets
        ):
            last_stmt_is_all = True
        elif (
            isinstance(last_stmt, ast.AnnAssign)
            and isinstance(last_stmt.target, ast.Name)
            and last_stmt.value is not None
        ):
            last_stmt_is_all = last_stmt.target.id == "__all__"

    auditor = _ScopedAuditor(path)
    auditor.visit(tree)
    findings = auditor.findings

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

    missing: list[str] = [t for t in args.targets if not Path(t).exists()]
    if missing:
        for target_str in missing:
            print(
                f"error: target path does not exist: {target_str}",
                file=sys.stderr,
            )
        return 1

    all_findings: list[str] = []
    scanned: int = 0
    for target_str in args.targets:
        target = Path(target_str)
        files = [target] if target.is_file() else sorted(target.rglob("*.py"))
        for py_file in files:
            if target.is_dir() and py_file.is_symlink():
                continue
            if any(part in _SKIP_DIRS for part in py_file.parts):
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
