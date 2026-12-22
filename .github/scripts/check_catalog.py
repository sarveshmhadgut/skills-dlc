#!/usr/bin/env python3
"""Verify alignment between skills/, Catalog/, Skills Architecture.canvas, Welcome.md, and skills/README.md."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main() -> int:
    skills_dir = ROOT / "skills"
    catalog_dir = ROOT / "Catalog"

    disk_skills = sorted(
        p.name for p in skills_dir.iterdir() if p.is_dir() and (p / "SKILL.md").exists()
    )
    cat_skills = sorted(p.stem for p in catalog_dir.glob("*.md"))

    if disk_skills != cat_skills:
        missing_in_cat = sorted(set(disk_skills) - set(cat_skills))
        extra_in_cat = sorted(set(cat_skills) - set(disk_skills))
        print(
            f"ERROR: Catalog mismatch. Missing: {missing_in_cat}, Extra: {extra_in_cat}"
        )
        return 1

    for name in cat_skills:
        text = (catalog_dir / f"{name}.md").read_text(encoding="utf-8")
        if (
            'description: "' not in text
            or f"source: skills/{name}/SKILL.md" not in text
            or f"![[skills/{name}/SKILL]]" not in text
        ):
            print(f"ERROR: Catalog/{name}.md is missing required metadata or embed.")
            return 1

    canvas = json.loads(
        (ROOT / "Skills Architecture.canvas").read_text(encoding="utf-8")
    )
    canvas_skills = sorted(
        {
            m.group(1)
            for node in canvas.get("nodes", [])
            if (m := re.search(r"\[\[Catalog/([^|\]]+)", node.get("text", "")))
        }
    )
    if disk_skills != canvas_skills:
        missing_canvas = sorted(set(disk_skills) - set(canvas_skills))
        extra_canvas = sorted(set(canvas_skills) - set(disk_skills))
        print(
            f"ERROR: Canvas mismatch. Missing: {missing_canvas}, Extra: {extra_canvas}"
        )
        return 1

    welcome = (ROOT / "Welcome.md").read_text(encoding="utf-8")
    readme = (skills_dir / "README.md").read_text(encoding="utf-8")
    root_readme = (ROOT / "README.md").read_text(encoding="utf-8")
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
            r"\b(\d+)\s+(?:agent\s+|`SKILL\.md`\s+)?(?:skills|packages)\b",
            root_readme,
        )
        if match.group(1) != expected_count
    ]
    if stale_counts:
        print(
            f"ERROR: README.md has stale skill count(s) (expected {expected_count}): {stale_counts}"
        )
        return 1

    print(
        f"OK: {len(disk_skills)} skills aligned across skills/, Catalog/, "
        "Skills Architecture.canvas, Welcome.md, skills/README.md, and README.md."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())


__all__: list[str] = []
