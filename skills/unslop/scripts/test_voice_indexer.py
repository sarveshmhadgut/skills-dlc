"""Unit tests for voice_indexer.py."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from voice_indexer import (
    MAX_FILE_BYTES,
    _read_bounded_utf8,
    _strip_md_images_and_links,
    build_fingerprint,
    main,
    percentile,
    score_draft,
    strip_non_prose,
)

SAMPLE_CORPUS = """---
title: Notes
---

# Release notes

```python
print("ignored code block")
```

````markdown
```py
print("nested fence ignored")
```
````

<!-- html comment skipped -->
![diagram](assets/diagram.png)

| Col | Val |
| --- | --- |
| A | 1 |

- [ ] Task item skipped
* [x] Asterisk task skipped

> Quoted external text skipped.

The service starts fast, and it reads config once when booting.
If the file is missing, it exits with a clear error instead of guessing.
When traffic rises, the worker pool grows slowly, so memory stays bounded.
I keep timeouts short because hanging requests waste slots.
"""


def test_strip_non_prose_removes_structured_blocks() -> None:
    cleaned = strip_non_prose(SAMPLE_CORPUS)
    assert "ignored code block" not in cleaned
    assert "nested fence ignored" not in cleaned
    assert "html comment skipped" not in cleaned
    assert "diagram" not in cleaned
    assert "Task item skipped" not in cleaned
    assert "Asterisk task skipped" not in cleaned
    assert "Quoted external text" not in cleaned
    assert "| Col |" not in cleaned
    assert "The service starts fast" in cleaned


def test_strip_non_prose_handles_escapes_double_backticks_and_nested_parens() -> None:
    sample = (
        r"Literal \[not a link](https://example.com) and "
        "``code `inner` span`` plus "
        "[Wiki](https://en.wikipedia.org/wiki/Foo_(bar)). "
        "Unclosed <!-- comment stays visible."
    )
    cleaned = strip_non_prose(sample)
    assert "[not a link](https://example.com)" in cleaned
    assert "inner" not in cleaned
    assert "Wiki" in cleaned
    assert "Unclosed <!-- comment stays visible." in cleaned


def test_markdown_link_stripper_is_linear_and_preserves_markers() -> None:
    unclosed_brackets = "[" * 15000 + "]"
    unclosed_link = "[a](" + "( " * 9000
    nested_images = "![x](" * 5000 + ")" * 5000

    assert _strip_md_images_and_links(unclosed_brackets) == unclosed_brackets
    assert _strip_md_images_and_links(unclosed_link) == unclosed_link
    assert _strip_md_images_and_links(nested_images) == ""

    assert _strip_md_images_and_links(r"\[escaped\](url)") == "[escaped](url)"
    assert _strip_md_images_and_links("[a]((") == "[a](("
    assert _strip_md_images_and_links("[wiki](https://example/Foo_(bar))") == "wiki"


def test_markdown_link_stripper_clears_unclosed_paren_on_newline() -> None:
    sample = "[broken](https://example.com\n\nSecond (parenthetical) paragraph stays."
    assert _strip_md_images_and_links(sample) == sample


def test_build_fingerprint_and_score_similar_draft(tmp_path: Path) -> None:
    corpus_dir = tmp_path / "corpus"
    corpus_dir.mkdir()
    (corpus_dir / "note.md").write_text(SAMPLE_CORPUS, encoding="utf-8")

    fp = build_fingerprint(corpus_dir)
    assert fp["files_indexed"] == 1
    assert fp["total_words"] > 20
    assert fp["sentence_length"]["mean"] > 0

    report = score_draft(fp, SAMPLE_CORPUS)
    assert report["overall_score"] >= 80
    assert report["interpretation"] == "very close"


def test_build_fingerprint_skips_symlinks(tmp_path: Path) -> None:
    outside = tmp_path / "secret.md"
    outside.write_text(SAMPLE_CORPUS, encoding="utf-8")
    corpus_dir = tmp_path / "corpus"
    corpus_dir.mkdir()
    (corpus_dir / "escape.md").symlink_to(outside)

    with pytest.raises(ValueError, match="No usable prose"):
        build_fingerprint(corpus_dir)


def test_score_draft_rejects_tiny_and_invalid_inputs(tmp_path: Path) -> None:
    corpus_dir = tmp_path / "corpus"
    corpus_dir.mkdir()
    (corpus_dir / "note.md").write_text(SAMPLE_CORPUS, encoding="utf-8")
    fp = build_fingerprint(corpus_dir)

    with pytest.raises(ValueError, match="enough prose"):
        score_draft(fp, "Too short.")
    with pytest.raises(ValueError, match="must be finite"):
        bad_fp = dict(fp)
        bad_fp["sentence_length"] = {"mean": float("nan"), "std": 1.0, "p75": 10.0}
        score_draft(bad_fp, SAMPLE_CORPUS)
    for section, field in (
        ("sentence_length", "mean"),
        ("sentence_length", "std"),
        ("sentence_length", "p75"),
        ("punctuation", "commas_per_sentence"),
        ("top_connectors_per_1000_words", "and"),
    ):
        neg_fp = json.loads(json.dumps(fp))
        neg_fp[section][field] = -1.0
        with pytest.raises(ValueError, match="non-negative"):
            score_draft(neg_fp, SAMPLE_CORPUS)
    with pytest.raises(ValueError, match="empty list"):
        percentile([], 50)


def test_cli_diff_rejects_broken_symlink_and_oversized_file(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    corpus_file = tmp_path / "sample.md"
    corpus_file.write_text(SAMPLE_CORPUS, encoding="utf-8")
    broken_link = tmp_path / "broken.json"
    broken_link.symlink_to(tmp_path / "nonexistent.json")

    assert main(["diff", str(broken_link), str(corpus_file)]) == 1
    assert "symlink" in capsys.readouterr().err.lower()

    huge_file = tmp_path / "huge.md"
    huge_file.write_bytes(b"a" * (MAX_FILE_BYTES + 1))
    with pytest.raises(ValueError, match="byte limit"):
        _read_bounded_utf8(huge_file)


def test_cli_index_and_diff_modes_and_errors(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    corpus_file = tmp_path / "sample.md"
    corpus_file.write_text(SAMPLE_CORPUS, encoding="utf-8")
    fp_path = tmp_path / "fp.json"

    assert main(["index", str(tmp_path / "missing.md"), "--output", str(fp_path)]) == 1
    assert main(["index", str(corpus_file), "--output", str(fp_path)]) == 0
    assert fp_path.is_file()

    capsys.readouterr()
    assert main(["diff", str(fp_path), str(corpus_file), "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["overall_score"] >= 80
    assert "ellipses_per_100_words" in payload["punctuation_delta"]
    assert payload["sentence_length_ceiling"]["breach_count"] == 0
    assert payload["connector_similarity"] == 100.0

    capsys.readouterr()
    assert main(["diff", str(fp_path), str(corpus_file)]) == 0
    assert "Voice similarity:" in capsys.readouterr().out

    bad_json = tmp_path / "bad.json"
    bad_json.write_text("[1, 2, 3]", encoding="utf-8")
    assert main(["diff", str(bad_json), str(corpus_file)]) == 1

    corrupt_json = tmp_path / "corrupt.json"
    corrupt_json.write_text("{bad", encoding="utf-8")
    assert main(["diff", str(corrupt_json), str(corpus_file)]) == 1


def test_ttr_uses_fixed_200_word_window_and_tracks_content_words(
    tmp_path: Path,
) -> None:
    base_prose = (
        "Alpha beta gamma delta epsilon zeta eta theta iota kappa. "
        "Lambda mu nu xi omicron pi rho sigma tau upsilon. "
    )
    corpus_short = tmp_path / "short.md"
    corpus_long = tmp_path / "long.md"
    corpus_short.write_text(base_prose * 10, encoding="utf-8")
    corpus_long.write_text(base_prose * 15, encoding="utf-8")

    fp_short = build_fingerprint(corpus_short)
    fp_long = build_fingerprint(corpus_long)
    assert fp_short["avg_ttr"] == fp_long["avg_ttr"]
    assert "alpha" in fp_short["top_content_words"]
    assert "the" not in fp_short["top_content_words"]
    assert "ellipses_per_100_words" in fp_short["punctuation"]


def test_score_draft_detects_connector_rate_drift_and_p75_breach(
    tmp_path: Path,
) -> None:
    corpus_file = tmp_path / "sample.md"
    corpus_file.write_text(SAMPLE_CORPUS, encoding="utf-8")
    fp = build_fingerprint(corpus_file)

    drifted_draft = (
        "Short note... "
        "The worker reads every single line of configuration and validates every "
        "field and logs every branch and checks every retry counter before booting "
        "the process safely. "
        "Operators monitor dashboards constantly during deployments."
    )
    report = score_draft(fp, drifted_draft)
    assert report["sentence_length_ceiling"]["breach_count"] >= 1
    assert report["connector_similarity"] < 100.0
    assert report["punctuation_delta"]["ellipses_per_100_words"] > 0


__all__: list[str] = [
    "SAMPLE_CORPUS",
    "test_build_fingerprint_and_score_similar_draft",
    "test_build_fingerprint_skips_symlinks",
    "test_cli_diff_rejects_broken_symlink_and_oversized_file",
    "test_cli_index_and_diff_modes_and_errors",
    "test_markdown_link_stripper_clears_unclosed_paren_on_newline",
    "test_markdown_link_stripper_is_linear_and_preserves_markers",
    "test_score_draft_detects_connector_rate_drift_and_p75_breach",
    "test_score_draft_rejects_tiny_and_invalid_inputs",
    "test_strip_non_prose_handles_escapes_double_backticks_and_nested_parens",
    "test_strip_non_prose_removes_structured_blocks",
    "test_ttr_uses_fixed_200_word_window_and_tracks_content_words",
]
