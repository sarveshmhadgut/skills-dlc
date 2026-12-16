"""Unit tests for skill-audit vault organization, link, and canvas checks."""

from __future__ import annotations

import json
import sys
from pathlib import Path

SCRIPTS_DIR: Path = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from audit_skills import audit_vault


def test_audit_vault_flags_drift_links_and_canvas_overlaps(tmp_path: Path) -> None:
    """Vault auditor detects count drift, broken links, description drift, and canvas overlaps."""
    skill_dir = tmp_path / "skills" / "demo-skill"
    skill_dir.mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text(
        "---\nname: demo-skill\ndescription: Short desc.\n---\n# Demo\n",
        encoding="utf-8",
    )

    cat_dir = tmp_path / "Catalog"
    cat_dir.mkdir()
    (cat_dir / "demo-skill.md").write_text(
        '---\ndescription: "Old desc."\nsource: skills/demo-skill/SKILL.md\n---\n![[skills/demo-skill/SKILL]]\n',
        encoding="utf-8",
    )

    (tmp_path / "Welcome.md").write_text(
        "## Skills Map of Content (99 Active Skills)\n[[Catalog/missing-note|missing]]\n",
        encoding="utf-8",
    )
    (tmp_path / "README.md").write_text(
        "- [`skills/`](./skills/README.md) (99 skills) [bad](nope.md)\n",
        encoding="utf-8",
    )
    (tmp_path / "skills" / "README.md").write_text("# Skills\n", encoding="utf-8")

    canvas = {
        "nodes": [
            {
                "id": "a",
                "type": "text",
                "text": "A",
                "x": 0,
                "y": 0,
                "width": 100,
                "height": 100,
            },
            {
                "id": "b",
                "type": "text",
                "text": "B",
                "x": 50,
                "y": 50,
                "width": 100,
                "height": 100,
            },
        ],
        "edges": [{"id": "e1", "fromNode": "a", "toNode": "ghost"}],
    }
    (tmp_path / "Skills Architecture.canvas").write_text(
        json.dumps(canvas), encoding="utf-8"
    )

    findings = audit_vault(
        tmp_path, [skill_dir], {"demo-skill": {"description": "Short desc."}}
    )
    codes = {f.code for f in findings}
    assert {"VL001", "VL002", "VL003", "VL004"} <= codes


__all__: list[str] = []
