"""Unit tests for the skills catalog alignment checker."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import check_catalog


def _write_valid_repo(root: Path) -> None:
    skill_dir = root / "skills" / "alpha"
    skill_dir.mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text(
        "---\nname: alpha\ndescription: Alpha skill.\n---\n# Alpha\n",
        encoding="utf-8",
    )

    catalog_dir = root / "Catalog"
    catalog_dir.mkdir()
    (catalog_dir / "alpha.md").write_text(
        '---\ndescription: "Alpha skill."\n'
        "source: skills/alpha/SKILL.md\n"
        "---\n"
        "![[skills/alpha/SKILL]]\n",
        encoding="utf-8",
    )

    (root / "Skills Architecture.canvas").write_text(
        json.dumps(
            {
                "nodes": [
                    {
                        "id": "alpha",
                        "type": "text",
                        "text": "[[Catalog/alpha]]",
                        "x": 0,
                        "y": 0,
                        "width": 100,
                        "height": 100,
                    }
                ],
                "edges": [],
            }
        ),
        encoding="utf-8",
    )
    (root / "Welcome.md").write_text(
        "[[Catalog/alpha|alpha]]\n",
        encoding="utf-8",
    )
    (root / "skills" / "README.md").write_text(
        "# Skills\n\n- `alpha`\n",
        encoding="utf-8",
    )
    (root / "README.md").write_text("1 skill\n", encoding="utf-8")


def test_main_reports_success_for_aligned_repo(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _write_valid_repo(tmp_path)

    with patch.object(check_catalog, "ROOT", tmp_path):
        result = check_catalog.main()

    assert result == 0
    assert "OK: 1 skills aligned" in capsys.readouterr().out


def test_main_reports_catalog_mismatches(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _write_valid_repo(tmp_path)
    (tmp_path / "Catalog" / "extra.md").write_text(
        "extra catalog entry\n",
        encoding="utf-8",
    )

    with patch.object(check_catalog, "ROOT", tmp_path):
        result = check_catalog.main()

    assert result == 1
    captured = capsys.readouterr()
    assert "Catalog mismatch" in captured.out
    assert "Extra: ['extra']" in captured.out


def test_main_reports_missing_catalog_metadata(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _write_valid_repo(tmp_path)
    (tmp_path / "Catalog" / "alpha.md").write_text(
        "description: plain\n",
        encoding="utf-8",
    )

    with patch.object(check_catalog, "ROOT", tmp_path):
        result = check_catalog.main()

    assert result == 1
    assert "missing required metadata or embed" in capsys.readouterr().out


def test_main_reports_canvas_mismatch(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _write_valid_repo(tmp_path)
    (tmp_path / "Skills Architecture.canvas").write_text(
        json.dumps({"nodes": [], "edges": []}),
        encoding="utf-8",
    )

    with patch.object(check_catalog, "ROOT", tmp_path):
        result = check_catalog.main()

    assert result == 1
    assert "Canvas mismatch" in capsys.readouterr().out


def test_main_reports_missing_welcome_and_skills_readme_links(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _write_valid_repo(tmp_path)
    welcome_path = tmp_path / "Welcome.md"
    valid_welcome = welcome_path.read_text(encoding="utf-8")
    welcome_path.write_text("No skill links\n", encoding="utf-8")
    (tmp_path / "skills" / "README.md").write_text("No skill entry\n", encoding="utf-8")

    with patch.object(check_catalog, "ROOT", tmp_path):
        result = check_catalog.main()

    assert result == 1
    assert "Welcome.md missing links" in capsys.readouterr().out

    welcome_path.write_text(valid_welcome, encoding="utf-8")
    with patch.object(check_catalog, "ROOT", tmp_path):
        result = check_catalog.main()

    assert result == 1
    assert "skills/README.md missing entries" in capsys.readouterr().out


def test_main_reports_stale_root_readme_skill_count(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _write_valid_repo(tmp_path)
    (tmp_path / "README.md").write_text("99 skills\n", encoding="utf-8")

    with patch.object(check_catalog, "ROOT", tmp_path):
        result = check_catalog.main()

    assert result == 1
    assert "stale skill count" in capsys.readouterr().out


def test_main_reports_stale_root_readme_badge_count(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _write_valid_repo(tmp_path)
    (tmp_path / "README.md").write_text(
        "![Skills](https://img.shields.io/badge/skills-99-7CD6FF)\n",
        encoding="utf-8",
    )

    with patch.object(check_catalog, "ROOT", tmp_path):
        result = check_catalog.main()

    assert result == 1
    assert "stale skill count" in capsys.readouterr().out


def test_main_reports_duplicate_canvas_node(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _write_valid_repo(tmp_path)
    (tmp_path / "Skills Architecture.canvas").write_text(
        json.dumps(
            {
                "nodes": [
                    {
                        "id": "alpha-1",
                        "type": "text",
                        "text": "[[Catalog/alpha]]",
                        "x": 0,
                        "y": 0,
                        "width": 100,
                        "height": 100,
                    },
                    {
                        "id": "alpha-2",
                        "type": "text",
                        "text": "[[Catalog/alpha]]",
                        "x": 120,
                        "y": 0,
                        "width": 100,
                        "height": 100,
                    },
                ],
                "edges": [],
            }
        ),
        encoding="utf-8",
    )

    with patch.object(check_catalog, "ROOT", tmp_path):
        result = check_catalog.main()

    assert result == 1
    assert "Duplicate canvas catalog nodes" in capsys.readouterr().out


def test_main_reports_canvas_node_outside_groups(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _write_valid_repo(tmp_path)
    (tmp_path / "Skills Architecture.canvas").write_text(
        json.dumps(
            {
                "nodes": [
                    {
                        "id": "grp-1",
                        "type": "group",
                        "x": 0,
                        "y": 0,
                        "width": 200,
                        "height": 200,
                        "label": "Group",
                    },
                    {
                        "id": "alpha",
                        "type": "text",
                        "text": "[[Catalog/alpha]]",
                        "x": 300,
                        "y": 0,
                        "width": 100,
                        "height": 100,
                    },
                ],
                "edges": [],
            }
        ),
        encoding="utf-8",
    )

    with patch.object(check_catalog, "ROOT", tmp_path):
        result = check_catalog.main()

    assert result == 1
    assert "Canvas nodes outside group bounds" in capsys.readouterr().out


def test_main_reports_missing_skills_readme(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _write_valid_repo(tmp_path)
    (tmp_path / "skills" / "README.md").unlink()

    with patch.object(check_catalog, "ROOT", tmp_path):
        result = check_catalog.main()

    assert result == 1
    assert "skills/README.md is missing" in capsys.readouterr().out


def test_main_reports_malformed_canvas_json(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _write_valid_repo(tmp_path)
    (tmp_path / "Skills Architecture.canvas").write_text(
        "{ malformed json",
        encoding="utf-8",
    )

    with patch.object(check_catalog, "ROOT", tmp_path):
        result = check_catalog.main()

    assert result == 1
    assert (
        "Could not read or parse Skills Architecture.canvas" in capsys.readouterr().out
    )


def test_main_reports_canvas_node_missing_geometry_without_keyerror(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _write_valid_repo(tmp_path)
    (tmp_path / "Skills Architecture.canvas").write_text(
        json.dumps(
            {
                "nodes": [
                    {
                        "id": "grp-1",
                        "type": "group",
                        "x": 0,
                        "y": 0,
                        "width": 200,
                        "height": 200,
                        "label": "Group",
                    },
                    {
                        "id": "alpha",
                        "type": "text",
                        "text": "[[Catalog/alpha]]",
                    },
                ],
                "edges": [],
            }
        ),
        encoding="utf-8",
    )

    with patch.object(check_catalog, "ROOT", tmp_path):
        result = check_catalog.main()

    assert result == 1
    assert "Canvas nodes outside group bounds" in capsys.readouterr().out


def test_main_rejects_stale_or_missing_assets_metadata(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _write_valid_repo(tmp_path)
    (tmp_path / "skills" / "alpha" / "scripts").mkdir(parents=True)
    catalog_note = tmp_path / "Catalog" / "alpha.md"
    base_note = catalog_note.read_text(encoding="utf-8")

    with patch.object(check_catalog, "ROOT", tmp_path):
        assert check_catalog.main() == 1
    assert "**Assets** mismatch" in capsys.readouterr().out

    catalog_note.write_text(
        base_note + "\n**Assets**: `scripts/`, `references/`\n", encoding="utf-8"
    )
    with patch.object(check_catalog, "ROOT", tmp_path):
        assert check_catalog.main() == 1
    assert "**Assets** mismatch" in capsys.readouterr().out

    catalog_note.write_text(base_note + "\n**Assets**: `scripts/`\n", encoding="utf-8")
    with patch.object(check_catalog, "ROOT", tmp_path):
        assert check_catalog.main() == 0


def test_main_rejects_duplicate_and_traversal_assets_entries(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _write_valid_repo(tmp_path)
    (tmp_path / "skills" / "alpha" / "scripts").mkdir(parents=True)
    catalog_note = tmp_path / "Catalog" / "alpha.md"
    base_note = catalog_note.read_text(encoding="utf-8")

    catalog_note.write_text(
        base_note + "\n**Assets**: `scripts/`, `scripts/`\n", encoding="utf-8"
    )
    with patch.object(check_catalog, "ROOT", tmp_path):
        assert check_catalog.main() == 1
    assert "duplicate **Assets** entries" in capsys.readouterr().out

    catalog_note.write_text(
        base_note + "\n**Assets**: `scripts/../scripts/`\n", encoding="utf-8"
    )
    with patch.object(check_catalog, "ROOT", tmp_path):
        assert check_catalog.main() == 1
    assert "invalid **Assets** path" in capsys.readouterr().out

    catalog_note.write_text(
        base_note + "\n**Assets**: `/etc/passwd`\n", encoding="utf-8"
    )
    with patch.object(check_catalog, "ROOT", tmp_path):
        assert check_catalog.main() == 1
    assert "invalid **Assets** path" in capsys.readouterr().out


def test_main_ignores_symlinked_skill_dirs_and_files(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _write_valid_repo(tmp_path)
    target_dir = tmp_path / "external_beta"
    target_dir.mkdir()
    target_skill = target_dir / "SKILL.md"
    target_skill.write_text(
        "---\nname: beta\ndescription: Beta skill.\n---\n# Beta\n",
        encoding="utf-8",
    )
    (tmp_path / "skills" / "beta-dir-link").symlink_to(target_dir)

    gamma_dir = tmp_path / "skills" / "gamma-file-link"
    gamma_dir.mkdir()
    (gamma_dir / "SKILL.md").symlink_to(target_skill)

    with patch.object(check_catalog, "ROOT", tmp_path):
        result = check_catalog.main()

    assert result == 0
    assert "OK: 1 skills aligned" in capsys.readouterr().out


def test_main_rejects_symlinked_catalog_entry(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _write_valid_repo(tmp_path)
    cat_file = tmp_path / "Catalog" / "alpha.md"
    outside = tmp_path / "external_alpha.md"
    outside.write_text(cat_file.read_text(encoding="utf-8"), encoding="utf-8")
    cat_file.unlink()
    cat_file.symlink_to(outside)

    with patch.object(check_catalog, "ROOT", tmp_path):
        result = check_catalog.main()

    assert result == 1
    assert "Catalog mismatch" in capsys.readouterr().out


def test_main_rejects_symlinked_asset_escaping_skill_dir(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _write_valid_repo(tmp_path)
    outside_dir = tmp_path / "outside_scripts"
    outside_dir.mkdir()
    (outside_dir / "helper.sh").write_text("#!/bin/sh\n", encoding="utf-8")
    skill_dir = tmp_path / "skills" / "alpha"
    scripts_dir = skill_dir / "scripts"
    scripts_dir.mkdir()
    (scripts_dir / "escape.sh").symlink_to(outside_dir / "helper.sh")
    catalog_note = tmp_path / "Catalog" / "alpha.md"
    catalog_note.write_text(
        catalog_note.read_text(encoding="utf-8")
        + "\n**Assets**: `scripts/escape.sh`\n",
        encoding="utf-8",
    )

    with patch.object(check_catalog, "ROOT", tmp_path):
        result = check_catalog.main()

    assert result == 1
    assert "invalid **Assets** path" in capsys.readouterr().out


def test_main_reports_unreadable_catalog_and_readme(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _write_valid_repo(tmp_path)
    cat_file = tmp_path / "Catalog" / "alpha.md"
    valid_cat = cat_file.read_text(encoding="utf-8")
    cat_file.write_bytes(b"\xff\xfe\x00")

    with patch.object(check_catalog, "ROOT", tmp_path):
        result = check_catalog.main()

    assert result == 1
    assert "Could not read Catalog/alpha.md" in capsys.readouterr().out

    cat_file.write_text(valid_cat, encoding="utf-8")
    (tmp_path / "README.md").write_bytes(b"\xff\xfe\x00")

    with patch.object(check_catalog, "ROOT", tmp_path):
        result = check_catalog.main()

    assert result == 1
    assert "Could not read documentation file" in capsys.readouterr().out


def test_main_canvas_anchor_bool_geometry_and_readme_packages_prose(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _write_valid_repo(tmp_path)
    (tmp_path / "Skills Architecture.canvas").write_text(
        json.dumps(
            {
                "nodes": [
                    {
                        "id": "grp-1",
                        "type": "group",
                        "x": 0,
                        "y": 0,
                        "width": 200,
                        "height": 200,
                    },
                    {
                        "id": "alpha",
                        "type": "text",
                        "text": "[[Catalog/alpha#Overview|alpha]]",
                        "x": 10,
                        "y": 10,
                        "width": 100,
                        "height": 100,
                    },
                ],
                "edges": [],
            }
        ),
        encoding="utf-8",
    )
    (tmp_path / "README.md").write_text(
        "1 skill. Requires 2 packages.\n", encoding="utf-8"
    )

    with patch.object(check_catalog, "ROOT", tmp_path):
        result = check_catalog.main()

    assert result == 0
    assert "OK: 1 skills aligned" in capsys.readouterr().out

    (tmp_path / "Skills Architecture.canvas").write_text(
        json.dumps(
            {
                "nodes": [
                    {
                        "id": "grp-1",
                        "type": "group",
                        "x": 0,
                        "y": 0,
                        "width": 200,
                        "height": 200,
                    },
                    {
                        "id": "alpha",
                        "type": "text",
                        "text": "[[Catalog/alpha]]",
                        "x": True,
                        "y": 0,
                        "width": 100,
                        "height": 100,
                    },
                ],
                "edges": [],
            }
        ),
        encoding="utf-8",
    )

    with patch.object(check_catalog, "ROOT", tmp_path):
        result = check_catalog.main()

    assert result == 1
    assert "Canvas nodes outside group bounds" in capsys.readouterr().out


__all__: list[str] = []
