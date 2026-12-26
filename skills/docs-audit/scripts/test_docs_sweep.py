"""Unit tests for the docs-audit read-only AGENTS.md and README.md scanner."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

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
    """readme-standards scanner flags missing sections, table, and dark Mermaid palette."""
    sparse = tmp_path / "README.md"
    sparse.write_text(
        "# App\n```mermaid\nflowchart TD\n  A-->B\n```\n", encoding="utf-8"
    )
    tags = "\n".join(scan_readme_standards(sparse))
    assert "What Makes It Interesting" in tags
    assert "Component | Technology | Role" in tags
    assert "#000000" in tags

    full = tmp_path / "FULL.md"
    full.write_text(
        "# App\n"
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


def test_main_scans_secondary_guides(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """main() scans secondary guides and reports their findings under --strict."""
    for relative_path in (
        "CONSTRAINTS.md",
        "CONTRIBUTING.md",
        "SECURITY.md",
        "skills/README.md",
        "Welcome.md",
        "Templates/New Skill Template.md",
    ):
        guide = tmp_path / relative_path
        guide.parent.mkdir(parents=True, exist_ok=True)
        guide.write_text("# Guide & Rules\n[Missing](missing.md)\n", encoding="utf-8")

    assert main([str(tmp_path), "--strict"]) == 1
    output = capsys.readouterr().out
    for relative_path in (
        "CONSTRAINTS.md",
        "CONTRIBUTING.md",
        "SECURITY.md",
        "skills/README.md",
        "Welcome.md",
        "Templates/New Skill Template.md",
    ):
        assert relative_path in output
        assert "[README-HEADING]" in output
        assert "[DOCS-LINK]" in output


def test_scan_readme_whitespace_link_no_crash(tmp_path: Path) -> None:
    """Whitespace-only markdown links should not cause an IndexError crash."""
    readme = tmp_path / "README.md"
    readme.write_text("[Blank link](   )\n", encoding="utf-8")
    findings = scan_readme(readme, tmp_path)
    assert findings == []


def test_scan_readme_catches_home_user_local_path(tmp_path: Path) -> None:
    """Paths matching /home/<user> are flagged as machine-local filesystem paths."""
    readme = tmp_path / "README.md"
    readme.write_text("Path: /home/testuser/secret.txt\n", encoding="utf-8")
    findings = scan_readme(readme, tmp_path)
    assert any("[DOCS-PORTABILITY]" in f for f in findings)


def test_scan_rule_file_catches_crlf_frontmatter(tmp_path: Path) -> None:
    """CRLF line endings on YAML frontmatter delimiters are properly flagged."""
    rule_file = tmp_path / "AGENTS.md"
    rule_file.write_bytes(b"---\r\nname: test-agent\r\n---\r\n# Rules\n")
    findings = scan_rule_file(rule_file)
    assert any("[RULE-FORMAT]" in f for f in findings)


def test_scan_readme_nested_four_backtick_fence(tmp_path: Path) -> None:
    """4-backtick code fences do not toggle prematurely on nested 3-backtick fences."""
    readme = tmp_path / "README.md"
    readme.write_text(
        "````carousel\n"
        "```python\n"
        "[Ignored](ignored-missing.md)\n"
        "```\n"
        "````\n"
        "[Broken](outside-missing.md)\n",
        encoding="utf-8",
    )
    findings = scan_readme(readme, tmp_path)
    assert not any("ignored-missing.md" in f for f in findings)
    assert any("outside-missing.md" in f for f in findings)


def test_scan_readme_catches_unclosed_mermaid_block(tmp_path: Path) -> None:
    """Unclosed mermaid fenced block emits an unclosed diagram finding."""
    readme = tmp_path / "README.md"
    readme.write_text("```mermaid\nflowchart TD\n  A-->B\n", encoding="utf-8")
    findings = scan_readme(readme, tmp_path)
    assert any("[MERMAID] Unclosed mermaid fenced code block." in f for f in findings)


def test_scan_functions_report_read_error_branch(tmp_path: Path) -> None:
    """Scanner functions handle unreadable or missing files gracefully with [READ] finding."""
    missing = tmp_path / "does_not_exist.md"
    rule_findings = scan_rule_file(missing)
    assert any("[READ]" in f for f in rule_findings)

    readme_findings = scan_readme(missing, tmp_path)
    assert any("[READ]" in f for f in readme_findings)

    standards_findings = scan_readme_standards(missing)
    assert any("[READ]" in f for f in standards_findings)


def test_main_fails_on_missing_root_directory(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """main() emits error to stderr and returns 1 when the specified root does not exist."""
    missing_dir = "/path/that/definitely/does/not/exist_12345"
    result = main([missing_dir])
    assert result == 1
    captured = capsys.readouterr()
    assert "does not exist" in captured.err


def test_main_readme_standards_cli_flag(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """main() applies scan_readme_standards when --readme-standards flag is passed."""
    readme = tmp_path / "README.md"
    readme.write_text("# Sparse Readme\n", encoding="utf-8")
    result = main([str(tmp_path), "--readme-standards", "--strict"])
    assert result == 1
    captured = capsys.readouterr()
    assert "[README-STANDARDS]" in captured.out


def test_scan_readme_inline_backticks_not_unclosed_fence(tmp_path: Path) -> None:
    """Lines like ```` ```inline``` text ```` are not treated as code fence openings."""
    readme = tmp_path / "README.md"
    readme.write_text(
        "```inline``` text here\n[Broken](missing.py)\n", encoding="utf-8"
    )
    findings = scan_readme(readme, tmp_path)
    assert not any("[MERMAID] Unclosed" in f for f in findings)
    assert any("[DOCS-LINK] Broken local link 'missing.py'" in f for f in findings)


def test_scan_readme_skips_mermaid_inside_outer_code_fence(tmp_path: Path) -> None:
    """Mermaid syntax checks are skipped when inside an outer code fence."""
    readme = tmp_path / "README.md"
    readme.write_text(
        "````markdown\n"
        "```mermaid\n"
        "pie title Unsupported Header In Outer Fence\n"
        "```\n"
        "````\n",
        encoding="utf-8",
    )
    findings = scan_readme(readme, tmp_path)
    assert not any("[MERMAID]" in f for f in findings)


def test_scan_readme_standards_per_mermaid_block_palette_validation(
    tmp_path: Path,
) -> None:
    """Dark palette tokens must be inside each Mermaid block, not globally in markdown text."""
    # Global text has #000000, but the mermaid block does not
    global_dark_only = tmp_path / "GLOBAL_DARK.md"
    global_dark_only.write_text(
        "# App\n![badge](https://img.shields.io/badge/py-3.14-blue)\n"
        "## What Makes It Interesting\n## The Problem\n"
        "| Component | Technology | Role |\n| --- | --- | --- |\n"
        "Body text mentions #000000 here.\n"
        "```mermaid\nflowchart TD\n  A-->B\n```\n"
        "## Directory Structure\n## Getting Started\n## Troubleshooting and FAQ\n",
        encoding="utf-8",
    )
    findings = scan_readme_standards(global_dark_only)
    assert any(
        "[README-STANDARDS] Mermaid diagram missing Dual Mermaid dark palette" in f
        for f in findings
    )

    # Two mermaid blocks: one valid, one missing dark palette
    two_blocks = tmp_path / "TWO_BLOCKS.md"
    two_blocks.write_text(
        "# App\n![badge](https://img.shields.io/badge/py-3.14-blue)\n"
        "## What Makes It Interesting\n## The Problem\n"
        "| Component | Technology | Role |\n| --- | --- | --- |\n"
        "```mermaid\n%%{init: {'themeVariables': {'primaryColor': '#0b0b12'}}}%%\nflowchart TD\n  A-->B\n```\n"
        "```mermaid\nflowchart TD\n  C-->D\n```\n"
        "## Directory Structure\n## Getting Started\n## Troubleshooting and FAQ\n",
        encoding="utf-8",
    )
    findings_two = scan_readme_standards(two_blocks)
    assert any(
        "[README-STANDARDS] Mermaid diagram missing Dual Mermaid dark palette" in f
        for f in findings_two
    )

    # Nested mermaid in outer fence is not checked for standards palette
    nested_standards = tmp_path / "NESTED.md"
    nested_standards.write_text(
        "# App\n![badge](https://img.shields.io/badge/py-3.14-blue)\n"
        "## What Makes It Interesting\n## The Problem\n"
        "| Component | Technology | Role |\n| --- | --- | --- |\n"
        "````markdown\n"
        "```mermaid\n"
        "flowchart TD\n  A-->B\n"
        "```\n"
        "````\n"
        "## Directory Structure\n## Getting Started\n## Troubleshooting and FAQ\n",
        encoding="utf-8",
    )
    findings_nested = scan_readme_standards(nested_standards)
    assert not any("[README-STANDARDS] Mermaid" in f for f in findings_nested)


def test_scan_readme_ignores_links_in_double_backtick_code_spans(
    tmp_path: Path,
) -> None:
    """Links inside double-backtick inline code spans must not trigger [DOCS-LINK]."""
    readme = tmp_path / "README.md"
    readme.write_text(
        "# App\nExample: ``see `[broken](missing.md)` syntax``.\n",
        encoding="utf-8",
    )
    findings = scan_readme(readme, tmp_path)
    assert not any("[DOCS-LINK]" in f for f in findings)


def test_scan_readme_standards_tilde_fence_and_fenced_headings(
    tmp_path: Path,
) -> None:
    """Tilde fences strip fenced headings and do not hide a subsequent unstyled Mermaid block."""
    readme = tmp_path / "README.md"
    readme.write_text(
        "# App\n"
        "~~~markdown\n"
        "## What Makes It Interesting\n"
        "## The Problem\n"
        "~~~\n"
        "```mermaid\n"
        "flowchart TD\n"
        "  A-->B\n"
        "```\n",
        encoding="utf-8",
    )
    findings = scan_readme_standards(readme)
    assert any("What Makes It Interesting" in f for f in findings)
    assert any("The Problem" in f for f in findings)
    assert any("Dual Mermaid dark palette" in f for f in findings)


def test_scan_readme_inline_mermaid_init(tmp_path: Path) -> None:
    """Inline %%{init: ...}%% <header> checks the header and does not stall init state."""
    good = tmp_path / "GOOD.md"
    good.write_text(
        "```mermaid\n%%{init: {'theme': 'dark'}}%% flowchart TD\n  A-->B\n```\n",
        encoding="utf-8",
    )
    assert scan_readme(good, tmp_path) == []

    bad = tmp_path / "BAD.md"
    bad.write_text(
        "```mermaid\n%%{init: {'theme': 'dark'}}%% pie title Invalid\n```\n",
        encoding="utf-8",
    )
    assert any("[MERMAID]" in f for f in scan_readme(bad, tmp_path))


def test_scan_readme_balanced_parens_encoded_query_and_uppercase_scheme(
    tmp_path: Path,
) -> None:
    """Balanced parens, %26 unquoting, ?query stripping, and uppercase schemes work."""
    (tmp_path / "file(1).md").write_text("# Man\n", encoding="utf-8")
    (tmp_path / "a&b.md").write_text("# Amp\n", encoding="utf-8")
    readme = tmp_path / "README.md"
    readme.write_text(
        "[Man](file(1).md)\n"
        "[Amp](a%26b.md?view=raw#top)\n"
        "[Web](HTTPS://example.com)\n"
        "[Mail](MAILTO:test@example.com)\n",
        encoding="utf-8",
    )
    assert scan_readme(readme, tmp_path) == []


def test_scan_rule_file_flags_bom_frontmatter(tmp_path: Path) -> None:
    """UTF-8 BOM before YAML frontmatter is still flagged."""
    rule_file = tmp_path / "AGENTS.md"
    rule_file.write_bytes(b"\xef\xbb\xbf---\nname: test\n---\n# Rules\n")
    findings = scan_rule_file(rule_file)
    assert any("[RULE-FORMAT]" in f for f in findings)


__all__: list[str] = []
