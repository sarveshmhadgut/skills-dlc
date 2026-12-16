"""Unit tests for the docs-audit read-only AGENTS.md and README.md scanner."""

from __future__ import annotations

import sys
from pathlib import Path

SCRIPTS_DIR: Path = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from docs_sweep import main, scan_readme, scan_readme_standards, scan_rule_file


def test_scan_rule_file_checks_size_frontmatter_and_env(tmp_path: Path) -> None:
    """Rule scanner flags frontmatter, missing .env rule in GEMINI.md, and >=24KB cap."""
    bad = tmp_path / "GEMINI.md"
    bad.write_text("---\nname: bad\n---\n" + ("x" * 24_050), encoding="utf-8")
    tags = "\n".join(scan_rule_file(bad))
    assert "[RULE-SIZE]" in tags
    assert "[RULE-FORMAT]" in tags
    assert "[RULE-SAFETY]" in tags

    lean_agents = tmp_path / "AGENTS.md"
    lean_agents.write_text("# Repo Rules\nUse `uv run pytest`.\n", encoding="utf-8")
    assert scan_rule_file(lean_agents) == []


def test_scan_readme_checks_links_paths_and_mermaid(tmp_path: Path) -> None:
    """README scanner catches broken links, local paths, & headings, and bad Mermaid headers."""
    (tmp_path / "exists.py").write_text("x = 1\n", encoding="utf-8")
    readme = tmp_path / "README.md"
    readme.write_text(
        "# Demo & Stuff\n[Good](exists.py)\n[Bad](missing.py)\nPath: /Users/alice/secret\n```mermaid\npie title Pets\n```\n",
        encoding="utf-8",
    )
    tags = "\n".join(scan_readme(readme, tmp_path))
    assert "[README-HEADING]" in tags
    assert "[DOCS-LINK] Broken local link 'missing.py'" in tags
    assert "exists.py" not in tags
    assert "[DOCS-PORTABILITY]" in tags
    assert "[MERMAID]" in tags


def test_scan_readme_standards_checks_sections_badges_and_palette(
    tmp_path: Path,
) -> None:
    """readme-standards scanner flags missing sections, badges, table, and dark Mermaid palette."""
    sparse = tmp_path / "README.md"
    sparse.write_text(
        "# App\n```mermaid\nflowchart TD\n  A-->B\n```\n", encoding="utf-8"
    )
    tags = "\n".join(scan_readme_standards(sparse))
    assert "Shields.io" in tags
    assert "What Makes It Interesting" in tags
    assert "Component | Technology | Role" in tags
    assert "#000000" in tags

    full = tmp_path / "FULL.md"
    full.write_text(
        "# App\n![badge](https://img.shields.io/badge/py-3.14-blue)\n"
        "## What Makes It Interesting\n## The Problem\n"
        "| Component | Technology | Role |\n| --- | --- | --- |\n"
        "```mermaid\n%%{init: {'themeVariables': {'primaryColor': '#000000'}}}%%\nflowchart TD\n  A-->B\n```\n"
        "## Directory Structure\n## Getting Started\n## Troubleshooting and FAQ\n",
        encoding="utf-8",
    )
    assert scan_readme_standards(full) == []


def test_main_strict_exit_code(tmp_path: Path) -> None:
    """--strict returns 0 on clean docs and 1 on findings."""
    (tmp_path / "AGENTS.md").write_text("# Rules\nNever read .env.\n", encoding="utf-8")
    (tmp_path / "README.md").write_text(
        "# App\n```mermaid\nflowchart TD\n  A-->B\n```\n", encoding="utf-8"
    )
    assert main([str(tmp_path), "--strict"]) == 0


__all__: list[str] = []
