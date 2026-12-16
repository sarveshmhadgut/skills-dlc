"""Unit tests for the cicd-audit read-only workflow and container scanner."""

from __future__ import annotations

import sys
from pathlib import Path

SCRIPTS_DIR: Path = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from cicd_sweep import main, scan_dockerfile, scan_dockerignore, scan_workflow


def test_scan_workflow_flags_injection_perms_and_unpinned(tmp_path: Path) -> None:
    """Workflow scanner flags missing permissions, pull_request_target, event injection, and tag pins."""
    wf = tmp_path / "ci.yml"
    wf.write_text(
        "name: CI\n"
        "on: [pull_request_target]\n"
        "jobs:\n"
        "  test:\n"
        "    runs-on: ubuntu-latest\n"
        "    steps:\n"
        "      - uses: actions/checkout@v4\n"
        "      - run: |\n"
        "          echo ${{ github.event.pull_request.title }}\n",
        encoding="utf-8",
    )
    tags = "\n".join(scan_workflow(wf))
    assert "[CI-PERMS]" in tags
    assert "[CI-TRIGGER]" in tags
    assert "[CI-PIN]" in tags
    assert "[CI-INJECTION]" in tags


def test_scan_workflow_clean_sha_pinned(tmp_path: Path) -> None:
    """SHA-pinned workflow with top-level permissions passes."""
    wf = tmp_path / "clean.yml"
    wf.write_text(
        "name: Clean\n"
        "on: [push]\n"
        "permissions:\n"
        "  contents: read\n"
        "jobs:\n"
        "  build:\n"
        "    runs-on: ubuntu-latest\n"
        "    steps:\n"
        "      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683\n"
        "      - run: echo ok\n",
        encoding="utf-8",
    )
    assert scan_workflow(wf) == []


def test_scan_dockerfile_and_dockerignore(tmp_path: Path) -> None:
    """Dockerfile and .dockerignore scanners detect missing hardening and pass clean configs."""
    bad_df = tmp_path / "Dockerfile"
    bad_df.write_text("FROM python:latest\nCMD ['python']\n", encoding="utf-8")
    df_tags = "\n".join(scan_dockerfile(bad_df))
    assert "Missing non-root USER" in df_tags
    assert "Missing HEALTHCHECK" in df_tags
    assert "Missing PID 1" in df_tags
    assert ":latest" in df_tags

    good_df = tmp_path / "Dockerfile.good"
    good_df.write_text(
        "FROM python:3.14-slim\n"
        "RUN apt-get update && apt-get install -y dumb-init\n"
        "USER appuser\n"
        "HEALTHCHECK CMD true\n"
        "ENTRYPOINT ['dumb-init', '--']\n",
        encoding="utf-8",
    )
    assert scan_dockerfile(good_df) == []

    bad_di = tmp_path / ".dockerignore"
    bad_di.write_text("*.pyc\n", encoding="utf-8")
    assert len(scan_dockerignore(bad_di)) == 3


def test_main_strict_exit_code(tmp_path: Path) -> None:
    """--strict exits 1 when findings exist."""
    (tmp_path / ".dockerignore").write_text("*.pyc\n", encoding="utf-8")
    assert main([str(tmp_path), "--strict"]) == 1


__all__: list[str] = []
