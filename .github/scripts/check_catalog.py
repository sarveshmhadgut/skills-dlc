#!/usr/bin/env python3
"""Verify alignment between skills/, Catalog/, Skills Architecture.canvas, Welcome.md, and skills/README.md."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _is_safe_asset(skill_dir: Path, item: str) -> bool:
    parts = Path(item).parts
    if item.startswith(("/", "./")) or "/./" in item or ".." in parts or "." in parts:
        return False
    target = skill_dir / item
    if target.is_symlink():
        return False
    try:
        return target.resolve().is_relative_to(skill_dir.resolve())
    except (OSError, RuntimeError):
        return False


def main() -> int:
    skills_dir = ROOT / "skills"
    catalog_dir = ROOT / "Catalog"

    if not skills_dir.is_dir() or not catalog_dir.is_dir():
        print("ERROR: skills/ or Catalog/ directory is missing.")
        return 1

    disk_skills = sorted(
        p.name
        for p in skills_dir.iterdir()
        if not p.is_symlink()
        and p.is_dir()
        and not (p / "SKILL.md").is_symlink()
        and (p / "SKILL.md").is_file()
    )
    catalog_root = catalog_dir.resolve()
    cat_skills = sorted(
        p.stem
        for p in catalog_dir.glob("*.md")
        if not p.is_symlink()
        and p.is_file()
        and p.resolve().is_relative_to(catalog_root)
    )

    if disk_skills != cat_skills:
        missing_in_cat = sorted(set(disk_skills) - set(cat_skills))
        extra_in_cat = sorted(set(cat_skills) - set(disk_skills))
        print(
            f"ERROR: Catalog mismatch. Missing: {missing_in_cat}, Extra: {extra_in_cat}"
        )
        return 1

    for name in cat_skills:
        try:
            text = (catalog_dir / f"{name}.md").read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            print(f"ERROR: Could not read Catalog/{name}.md: {exc}")
            return 1
        if (
            'description: "' not in text
            or f"source: skills/{name}/SKILL.md" not in text
            or f"![[skills/{name}/SKILL]]" not in text
        ):
            print(f"ERROR: Catalog/{name}.md is missing required metadata or embed.")
            return 1
        skill_dir = skills_dir / name
        expected_assets = {
            f"{subdir}/"
            for subdir in (
                "references",
                "scripts",
                "docs",
                "assets",
                "examples",
                "resources",
            )
            if (skill_dir / subdir).is_dir()
        }
        assets_line = re.search(r"^\*\*Assets\*\*:\s*(.+)$", text, re.MULTILINE)
        raw_assets = (
            re.findall(r"`([^`]+)`", assets_line.group(1)) if assets_line else []
        )
        duplicates = sorted({item for item in raw_assets if raw_assets.count(item) > 1})
        if duplicates:
            print(
                f"ERROR: Catalog/{name}.md has duplicate **Assets** entries: {duplicates}."
            )
            return 1
        actual_assets = set(raw_assets)
        unsafe_assets = sorted(
            item for item in actual_assets if not _is_safe_asset(skill_dir, item)
        )
        if unsafe_assets:
            print(
                f"ERROR: Catalog/{name}.md has invalid **Assets** path(s): {unsafe_assets}."
            )
            return 1
        normalized_actual = {item.split("/", 1)[0] + "/" for item in actual_assets}
        missing_paths = sorted(
            item for item in actual_assets if not (skill_dir / item).exists()
        )
        if normalized_actual != expected_assets or missing_paths:
            print(
                f"ERROR: Catalog/{name}.md **Assets** mismatch: "
                f"found {sorted(actual_assets)}, expected dirs {sorted(expected_assets)}, "
                f"missing {missing_paths}."
            )
            return 1

    canvas_path = ROOT / "Skills Architecture.canvas"
    try:
        canvas = json.loads(canvas_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        print(f"ERROR: Could not read or parse {canvas_path.name}: {exc}")
        return 1
    if not isinstance(canvas, dict) or not isinstance(canvas.get("nodes"), list):
        print(f"ERROR: {canvas_path.name} must be a JSON object with a 'nodes' list.")
        return 1
    nodes = [n for n in canvas["nodes"] if isinstance(n, dict)]
    canvas_links = [
        m.group(1)
        for node in nodes
        if isinstance(node.get("text"), str)
        and (m := re.search(r"\[\[Catalog/([^|#\]]+)", node["text"]))
    ]
    duplicate_canvas = sorted(
        {name for name in canvas_links if canvas_links.count(name) > 1}
    )
    if duplicate_canvas:
        print(f"ERROR: Duplicate canvas catalog nodes: {duplicate_canvas}")
        return 1

    groups = [
        n
        for n in nodes
        if n.get("type") == "group"
        and all(_is_number(n.get(k)) for k in ("x", "y", "width", "height"))
    ]
    if groups:
        out_of_group = [
            node.get("id", "<unknown>")
            for node in nodes
            if node.get("type") == "text"
            and isinstance(node.get("text"), str)
            and re.search(r"\[\[Catalog/([^|#\]]+)", node["text"])
            and not (
                all(_is_number(node.get(k)) for k in ("x", "y", "width", "height"))
                and any(
                    node["x"] >= g["x"]
                    and node["y"] >= g["y"]
                    and node["x"] + node["width"] <= g["x"] + g["width"]
                    and node["y"] + node["height"] <= g["y"] + g["height"]
                    for g in groups
                )
            )
        ]
        if out_of_group:
            print(f"ERROR: Canvas nodes outside group bounds: {out_of_group}")
            return 1

    canvas_skills = sorted(set(canvas_links))
    if disk_skills != canvas_skills:
        missing_canvas = sorted(set(disk_skills) - set(canvas_skills))
        extra_canvas = sorted(set(canvas_skills) - set(disk_skills))
        print(
            f"ERROR: Canvas mismatch. Missing: {missing_canvas}, Extra: {extra_canvas}"
        )
        return 1

    welcome_path = ROOT / "Welcome.md"
    skills_readme_path = skills_dir / "README.md"
    root_readme_path = ROOT / "README.md"
    for required_path in (skills_readme_path, welcome_path, root_readme_path):
        if required_path.is_symlink() or not required_path.is_file():
            print(f"ERROR: {required_path} is missing.")
            return 1

    try:
        welcome = welcome_path.read_text(encoding="utf-8")
        readme = skills_readme_path.read_text(encoding="utf-8")
        root_readme = root_readme_path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"ERROR: Could not read documentation file: {exc}")
        return 1
    missing_welcome = [s for s in disk_skills if f"[[Catalog/{s}|{s}]]" not in welcome]
    missing_readme = [s for s in disk_skills if f"`{s}`" not in readme]
    if missing_welcome:
        print(f"ERROR: Welcome.md missing links for: {missing_welcome}")
        return 1
    if missing_readme:
        print(f"ERROR: skills/README.md missing entries for: {missing_readme}")
        return 1

    expected_count = str(len(disk_skills))
    stale_counts = [
        match.group(0)
        for match in re.finditer(
            r"\b(\d+)\s+(?:(?:agent\s+)?skills?|`SKILL\.md`\s+packages?)\b",
            root_readme,
        )
        if match.group(1) != expected_count
    ]
    stale_badges = [
        match.group(0)
        for match in re.finditer(r"badge/skills-(\d+)-", root_readme)
        if match.group(1) != expected_count
    ]
    if stale_counts or stale_badges:
        print(
            f"ERROR: README.md has stale skill count(s) (expected {expected_count}): "
            f"{stale_counts + stale_badges}"
        )
        return 1

    print(
        f"OK: {len(disk_skills)} skills aligned across skills/, Catalog/, "
        "Skills Architecture.canvas, Welcome.md, skills/README.md, and README.md."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())


__all__: list[str] = ["ROOT", "main"]
