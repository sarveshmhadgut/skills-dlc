"""Unit tests for the cicd-audit read-only workflow and container scanner."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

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


def test_scan_dockerfile_rejects_numeric_and_root_users(tmp_path: Path) -> None:
    """USER 0, USER 0:0, USER 00:0, USER 0 # root, USER root, and USER root:root do not satisfy non-root USER."""
    template = (
        "FROM python:3.14-slim\n"
        "RUN apt-get update && apt-get install -y dumb-init\n"
        "{user}\n"
        "HEALTHCHECK CMD true\n"
        "ENTRYPOINT ['dumb-init', '--']\n"
    )
    rejected = [
        "USER 0",
        "USER 0:0",
        "USER 00:0",
        "USER 0 # root",
        "USER 0 ",
        "USER root",
        "USER root:root",
        "USER root # privileged",
    ]
    for idx, user in enumerate(rejected):
        df = tmp_path / f"Dockerfile.rejected{idx}"
        df.write_text(template.format(user=user), encoding="utf-8")
        tags = "\n".join(scan_dockerfile(df))
        assert "Missing non-root USER" in tags

    accepted = ["USER 1000", "USER 1000:1000", "USER appuser", "USER appuser:app"]
    for idx, user in enumerate(accepted):
        df = tmp_path / f"Dockerfile.accepted{idx}"
        df.write_text(template.format(user=user), encoding="utf-8")
        assert scan_dockerfile(df) == []


def test_scan_dockerfile_multistage_final_stage_inspected(tmp_path: Path) -> None:
    """Multi-stage builds inspect the final stage's last USER instruction."""
    # Stage 1 has USER appuser, but final stage omits USER
    df_missing_final = tmp_path / "Dockerfile.multistage_missing"
    df_missing_final.write_text(
        "FROM python:3.14-slim AS builder\n"
        "USER appuser\n"
        "# Comment with FROM fake\n"
        "FROM python:3.14-slim AS runner\n"
        "RUN echo hello\n"
        "HEALTHCHECK CMD true\n"
        "ENTRYPOINT ['dumb-init', '--']\n",
        encoding="utf-8",
    )
    assert "Missing non-root USER" in "\n".join(scan_dockerfile(df_missing_final))

    # Stage 1 has USER appuser, final stage has USER root
    df_reverted_root = tmp_path / "Dockerfile.multistage_reverted"
    df_reverted_root.write_text(
        "FROM python:3.14-slim AS builder\n"
        "USER appuser\n"
        "FROM python:3.14-slim AS runner\n"
        "USER root\n"
        "HEALTHCHECK CMD true\n"
        "ENTRYPOINT ['dumb-init', '--']\n",
        encoding="utf-8",
    )
    assert "Missing non-root USER" in "\n".join(scan_dockerfile(df_reverted_root))

    # Stage 1 has USER root, final stage has USER appuser
    df_clean_multistage = tmp_path / "Dockerfile.multistage_clean"
    df_clean_multistage.write_text(
        "FROM python:3.14-slim AS builder\n"
        "USER root\n"
        "FROM python:3.14-slim AS runner\n"
        "USER appuser\n"
        "HEALTHCHECK CMD true\n"
        "ENTRYPOINT ['dumb-init', '--']\n",
        encoding="utf-8",
    )
    assert scan_dockerfile(df_clean_multistage) == []


def test_scan_dockerignore_exact_matches_and_comments(tmp_path: Path) -> None:
    """Comments/negations are ignored and normalized patterns (.env*, **/, leading /) are supported."""
    good = tmp_path / ".dockerignore.good"
    good.write_text(
        "# keep secrets out\n!.env.example\n.env\n.git/\n.venv/\n",
        encoding="utf-8",
    )
    assert scan_dockerignore(good) == []

    normalized_good = tmp_path / ".dockerignore.normalized"
    normalized_good.write_text(
        f"**{'/'}.env*\n**/.git/\n/.venv\n",
        encoding="utf-8",
    )
    assert scan_dockerignore(normalized_good) == []

    env_dot_good = tmp_path / ".dockerignore.envdot"
    env_dot_good.write_text(
        ".env.*\n.git\n**/.venv\n",
        encoding="utf-8",
    )
    assert scan_dockerignore(env_dot_good) == []

    bad = tmp_path / ".dockerignore.bad"
    bad.write_text(
        "# .env\n!.env\n.gitignore\n.venv-old\n",
        encoding="utf-8",
    )
    tags = "\n".join(scan_dockerignore(bad))
    assert "Missing '.env' exclusion" in tags
    assert "Missing '.git' exclusion" in tags
    assert "Missing '.venv' exclusion" in tags


def test_scanners_read_errors(tmp_path: Path) -> None:
    """Unreadable/non-UTF-8 workflow, Dockerfile, and .dockerignore return [READ] findings."""
    for name, scanner in (
        ("bad.yml", scan_workflow),
        ("Dockerfile.bad", scan_dockerfile),
        (".dockerignore.bad", scan_dockerignore),
    ):
        path = tmp_path / name
        path.write_bytes(b"\xff\xfe\x00")
        tags = "\n".join(scanner(path))
        assert "[READ] Could not read" in tags


def test_main_missing_root_exits_nonzero(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Missing root path reports an error to stderr and returns 1."""
    missing = tmp_path / "missing-root"
    assert main([str(missing), "--strict"]) == 1
    captured = capsys.readouterr()
    assert str(missing) in captured.err


def test_main_strict_exit_code(tmp_path: Path) -> None:
    """--strict exits 1 when findings exist."""
    (tmp_path / ".dockerignore").write_text("*.pyc\n", encoding="utf-8")
    assert main([str(tmp_path), "--strict"]) == 1


def test_scan_workflow_quoted_run_comments_and_escaped_quotes(tmp_path: Path) -> None:
    wf = tmp_path / "quoted.yml"
    wf.write_text(
        "permissions:\n"
        "  contents: read\n"
        "jobs:\n"
        "  test:\n"
        "    steps:\n"
        "      - run: 'echo a # b'\n"
        "        env:\n"
        "          MSG: ${{ github.event.issue.title }}\n"
        '      - run: "echo \\\\\\""\n'
        "        env:\n"
        "          OTHER: ${{ github.event.issue.title }}\n"
        "      - uses: owner/action@main\n",
        encoding="utf-8",
    )
    tags = "\n".join(scan_workflow(wf))
    assert "[CI-INJECTION]" not in tags
    assert "[CI-PIN]" in tags
    assert "owner/action@main" in tags


def test_scan_dockerfile_last_healthcheck_continuation_and_aliases(
    tmp_path: Path,
) -> None:
    df = tmp_path / "Dockerfile.last"
    df.write_text(
        "FROM python:3.14 AS builder\n"
        "FROM builder AS final\n"
        "USER appuser\n"
        "HEALTHCHECK CMD true\n"
        "HEALTHCHECK NONE\n"
        "RUN apt-get update && \\\n"
        "    apt-get install -y dumb-init\n"
        "ENTRYPOINT ['dumb-init', '--']\n",
        encoding="utf-8",
    )
    tags = "\n".join(scan_dockerfile(df))
    assert "Missing HEALTHCHECK" in tags
    assert ":latest" not in tags
    assert "lacks explicit tag" not in tags

    continued = tmp_path / "Dockerfile.continued"
    continued.write_text(
        "FROM python:3.14-slim AS runner\n"
        "USER appuser\n"
        "HEALTHCHECK CMD true\n"
        "ENTRYPOINT ['dumb-init', '--']\\\n"
        " && echo ready\n",
        encoding="utf-8",
    )
    assert "Missing PID 1" not in "\n".join(scan_dockerfile(continued))


def test_dockerignore_normalizes_dot_slash_and_uses_case_sensitive_matches(
    tmp_path: Path,
) -> None:
    di = tmp_path / ".dockerignore.case"
    di.write_text("./" + ".env\n./.git/\n./.venv\n", encoding="utf-8")
    assert scan_dockerignore(di) == []


def test_scan_workflow_quoted_perms_uses_comments_and_events(tmp_path: Path) -> None:
    """Quoted permission keys, quoted uses:, comment |, comment pull_request_target, and extra untrusted events."""
    wf_flow = tmp_path / "flow.yml"
    wf_flow.write_text(
        "permissions: {'contents': 'write'}\n"
        "on: push # not pull_request_target\n"
        "# pull_request_target\n"
        "jobs:\n"
        "  test:\n"
        "    steps:\n"
        '      - uses: "actions/checkout@v4"\n'
        '      - uses: "./.github/actions/local"\n'
        "      - run: echo ok # |\n"
        "        env:\n"
        "          VAL: ${{ github.event.release.body }}\n",
        encoding="utf-8",
    )
    flow_tags = "\n".join(scan_workflow(wf_flow))
    assert "Broad write permission in flow map" in flow_tags
    assert "[CI-TRIGGER]" not in flow_tags
    assert "[CI-PIN] Action 'actions/checkout@v4'" in flow_tags
    assert "./.github/actions/local" not in flow_tags
    assert "[CI-INJECTION]" not in flow_tags

    wf_block = tmp_path / "block.yml"
    wf_block.write_text(
        "permissions:\n"
        "  'contents': 'write'\n"
        "jobs:\n"
        "  test:\n"
        "    steps:\n"
        "      - run: |\n"
        "          echo ${{ github.event.pull_request_review_comment.body }}\n"
        "          echo ${{ github.event.review_comment.body }}\n"
        "          echo ${{ github.event.commit_comment.body }}\n"
        "          echo ${{ github.event.pull_request_review.body }}\n"
        "          echo ${{ github.event.discussion_comment.body }}\n"
        "          echo ${{ github.event.release.name }}\n",
        encoding="utf-8",
    )
    block_findings = scan_workflow(wf_block)
    assert any("Broad write permission" in f for f in block_findings)
    assert sum("[CI-INJECTION]" in f for f in block_findings) == 6


def test_scan_dockerfile_continued_from_registry_port_and_init_entrypoint(
    tmp_path: Path,
) -> None:
    """Continued FROM reports start line, port-qualified untagged images are flagged, and RUN-only init fails."""
    df = tmp_path / "Dockerfile.port"
    df.write_text(
        "FROM --platform=linux/amd64 \\\n"
        "  localhost:5000/myorg/app\n"
        "RUN apt-get update && apt-get install -y tini\n"
        "USER appuser\n"
        "HEALTHCHECK CMD true\n"
        'CMD ["python"]\n',
        encoding="utf-8",
    )
    tags = "\n".join(scan_dockerfile(df))
    assert (
        ":1: [DOCKER] Base image 'localhost:5000/myorg/app' lacks explicit tag" in tags
    )
    assert "Missing PID 1 init wrapper" in tags

    df_tagged = tmp_path / "Dockerfile.port_tagged"
    df_tagged.write_text(
        "FROM localhost:5000/myorg/app:1.0\n"
        "USER appuser\n"
        "HEALTHCHECK CMD true\n"
        'ENTRYPOINT ["tini", "--"]\n',
        encoding="utf-8",
    )
    assert scan_dockerfile(df_tagged) == []


def test_scan_dockerignore_segment_aware_matching(tmp_path: Path) -> None:
    """Single * does not cross /, while ** matches nested paths."""
    slash_env = "/" + ".env"
    di_single = tmp_path / ".dockerignore.single"
    di_single.write_text(f"*.env\n!sub{slash_env}\n.git\n.venv\n", encoding="utf-8")
    assert scan_dockerignore(di_single) == []

    di_nested = tmp_path / ".dockerignore.nested"
    di_nested.write_text(
        f"**{slash_env}\n!sub{slash_env}\n.git\n.venv\n", encoding="utf-8"
    )
    assert "Negation re-includes '.env' file." in "\n".join(
        scan_dockerignore(di_nested)
    )


__all__: list[str] = []
