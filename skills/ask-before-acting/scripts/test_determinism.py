"""Determinism evaluation harness for the ask-before-acting skill."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parent
FIXTURES_PATH = SCRIPTS_DIR / "fixtures.json"


def load_fixtures(fixtures_path: Path | None = None) -> list[dict[str, Any]]:
    """Load prompt evaluation fixtures from fixtures.json."""
    target = FIXTURES_PATH if fixtures_path is None else fixtures_path
    data = json.loads(target.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise TypeError("fixtures.json must contain a list of fixture objects")
    for idx, item in enumerate(data):
        if not isinstance(item, dict):
            raise TypeError(f"fixtures.json[{idx}] must be a fixture object")
    return data


def validate_ask_question_args(args: dict[str, Any]) -> list[str]:
    """Validate ask_question tool call arguments against skill invariants."""
    errors: list[str] = []
    questions = args.get("questions", [])
    if not isinstance(questions, list) or not questions:
        return ["questions list is empty"]

    for idx, q in enumerate(questions):
        if not isinstance(q, dict):
            errors.append(f"question[{idx}] must be an object")
            continue
        is_multi = q.get("is_multi_select")
        if is_multi is not True:
            errors.append(f"question[{idx}] must set is_multi_select=true")
        question = q.get("question")
        if not isinstance(question, str) or not question.strip():
            errors.append(f"question[{idx}] must include a non-empty question string")
        options = q.get("options", [])
        if not isinstance(options, list):
            errors.append(f"question[{idx}] options must be a list")
            continue
        if len(options) < 2:
            errors.append(f"question[{idx}] has fewer than 2 options ({len(options)})")
        if not all(isinstance(opt, str) for opt in options):
            errors.append(f"question[{idx}] options must all be strings")
            continue
        seen: set[str] = set()
        for opt in options:
            normalized = opt.strip().lower()
            if not normalized:
                errors.append(f"question[{idx}] contains empty option")
                continue
            if normalized in seen:
                errors.append(f"question[{idx}] has duplicate option '{opt}'")
            seen.add(normalized)
            if normalized == "skip":
                errors.append(f"question[{idx}] contains forbidden 'Skip' option")
    return errors


def test_fixtures_schema() -> None:
    """Verify all fixtures have required fields and cover both classes."""
    fixtures = load_fixtures()
    assert len(fixtures) >= 6
    ids: set[str] = set()
    for fixture in fixtures:
        fixture_id = fixture.get("id")
        query = fixture.get("query")
        expect = fixture.get("expect_ask_question")
        assert isinstance(fixture_id, str) and fixture_id.strip()
        assert isinstance(query, str) and query.strip()
        assert isinstance(expect, bool)
        ids.add(fixture_id)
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
    joined = "\n".join(errors)
    assert len(errors) == 3
    assert "is_multi_select=true" in joined
    assert "fewer than 2 options" in joined
    assert "forbidden 'Skip' option" in joined
    assert validate_ask_question_args({}) == ["questions list is empty"]


def test_validate_ask_question_args_structural_checks() -> None:
    """Malformed structures, non-string options, and duplicate options are rejected."""
    payload: dict[str, Any] = {
        "questions": [
            "not-a-dict",
            {
                "question": "   ",
                "is_multi_select": True,
                "options": "not-a-list",
            },
            {
                "question": "Pick",
                "is_multi_select": True,
                "options": ["A", 3],
            },
            {
                "question": "Pick duplicate",
                "is_multi_select": True,
                "options": ["A", "A"],
            },
        ]
    }
    errors = validate_ask_question_args(payload)
    joined = "\n".join(errors)
    assert "question[0] must be an object" in joined
    assert "non-empty question string" in joined
    assert "options must be a list" in joined
    assert "options must all be strings" in joined
    assert "duplicate option 'A'" in joined


def test_validate_ask_question_args_rejects_non_bool_multi_select() -> None:
    """Truthy non-boolean values like 'false' must not satisfy is_multi_select=true."""
    payload: dict[str, Any] = {
        "questions": [
            {
                "question": "Pick two",
                "is_multi_select": "false",
                "options": ["Option one", "Option two"],
            }
        ]
    }
    errors = validate_ask_question_args(payload)
    assert any("is_multi_select=true" in err for err in errors)


def test_validate_ask_question_args_empty_and_normalized_duplicates() -> None:
    """Empty/whitespace options and case/whitespace-insensitive duplicates are rejected."""
    payload: dict[str, Any] = {
        "questions": [
            {
                "question": "Select updates",
                "is_multi_select": True,
                "options": ["  ", "Alpha", "  alpha  "],
            }
        ]
    }
    errors = validate_ask_question_args(payload)
    joined = "\n".join(errors)
    assert "empty option" in joined
    assert "duplicate option '  alpha  '" in joined


def test_load_fixtures_rejects_non_dict_entries(tmp_path: Path) -> None:
    """load_fixtures raises TypeError when any entry is not a JSON object."""
    bad_fixtures = tmp_path / "fixtures.json"
    bad_fixtures.write_text('[{"id": "a"}, "not-an-object"]', encoding="utf-8")
    try:
        load_fixtures(bad_fixtures)
    except TypeError as exc:
        assert "fixture object" in str(exc)
    else:
        raise AssertionError("Expected TypeError for non-dict fixture entry")


__all__: list[str] = ["load_fixtures", "validate_ask_question_args"]
