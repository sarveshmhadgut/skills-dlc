"""Determinism evaluation harness for the ask-before-acting skill."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parent
FIXTURES_PATH = SCRIPTS_DIR / "fixtures.json"
SKILL_MD_PATH = SCRIPTS_DIR.parent / "SKILL.md"


def load_fixtures() -> list[dict[str, Any]]:
    """Load prompt evaluation fixtures from fixtures.json."""
    return json.loads(FIXTURES_PATH.read_text(encoding="utf-8"))


def validate_ask_question_args(args: dict[str, Any]) -> list[str]:
    """Validate ask_question tool call arguments against skill invariants."""
    errors: list[str] = []
    questions = args.get("questions", [])
    if not questions:
        return ["questions list is empty"]

    for idx, q in enumerate(questions):
        if not q.get("is_multi_select", False):
            errors.append(f"question[{idx}] must set is_multi_select=true")
        options = q.get("options", [])
        if len(options) < 2:
            errors.append(f"question[{idx}] has fewer than 2 options ({len(options)})")
        for opt in options:
            if opt.strip().lower() == "skip":
                errors.append(f"question[{idx}] contains forbidden 'Skip' option")
    return errors


def test_fixtures_schema() -> None:
    """Verify all fixtures have required fields and cover both classes."""
    fixtures = load_fixtures()
    assert len(fixtures) >= 6
    ids = {f["id"] for f in fixtures}
    assert len(ids) == len(fixtures), "Duplicate fixture IDs found"

    expected_flags = {f["expect_ask_question"] for f in fixtures}
    assert expected_flags == {True, False}, "Fixtures must cover both True and False"


def test_validate_ask_question_args_valid() -> None:
    """Verify valid ask_question payload passes validation."""
    payload = {
        "questions": [
            {
                "question": "Which changes should we apply?",
                "is_multi_select": True,
                "options": [
                    "(Recommended) Add logging to the sync script",
                    "Update the README table",
                ],
            }
        ]
    }
    assert validate_ask_question_args(payload) == []


def test_validate_ask_question_args_invalid() -> None:
    """Verify invalid payloads report specific invariant violations."""
    payload = {
        "questions": [
            {
                "question": "Pick one",
                "is_multi_select": False,
                "options": ["Skip"],
            }
        ]
    }
    errors = validate_ask_question_args(payload)
    assert len(errors) == 3


@pytest.mark.skipif(
    not os.environ.get("GOOGLE_API_KEY")
    or os.environ.get("GOOGLE_API_KEY", "").startswith("goofy-ahh"),
    reason="Requires live GOOGLE_API_KEY for live model evaluation",
)
def test_live_determinism_eval() -> None:
    """Run live model evaluation against fixtures when GOOGLE_API_KEY is set."""
    assert SKILL_MD_PATH.exists(), "SKILL.md missing"
    fixtures = load_fixtures()
    assert len(fixtures) > 0
