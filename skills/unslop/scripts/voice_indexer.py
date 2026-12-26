#!/usr/bin/env python3
"""Build a statistical voice fingerprint and score drafts against it (stdlib only)."""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import stat
import statistics
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Final

EN_CONNECTORS: Final[tuple[str, ...]] = (
    "but",
    "and",
    "so",
    "because",
    "when",
    "while",
    "though",
    "although",
    "however",
    "still",
    "yet",
    "also",
    "even",
    "just",
    "maybe",
    "anyway",
    "always",
    "never",
    "often",
    "usually",
    "actually",
    "really",
    "clearly",
    "instead",
    "otherwise",
    "meanwhile",
    "then",
    "now",
    "here",
    "there",
    "already",
    "only",
    "both",
    "whether",
    "until",
    "unless",
    "since",
    "once",
    "if",
)

SUPPORTED_EXTENSIONS: Final[frozenset[str]] = frozenset({".md", ".txt"})
MIN_PROSE_CHARS: Final[int] = 100
MAX_FILE_BYTES: Final[int] = 2 * 1024 * 1024
TTR_WINDOW: Final[int] = 200
TTR_MIN_WORDS: Final[int] = 50
FUNCTION_WORDS: Final[frozenset[str]] = frozenset(
    {
        "the",
        "and",
        "for",
        "that",
        "this",
        "with",
        "from",
        "your",
        "have",
        "has",
        "had",
        "were",
        "was",
        "are",
        "been",
        "into",
        "they",
        "their",
        "them",
        "what",
        "when",
        "where",
        "which",
        "while",
        "will",
        "would",
        "could",
        "should",
        "about",
        "also",
        "only",
        "then",
        "than",
        "more",
        "some",
        "such",
        "just",
    }
)
FRONTMATTER_RE: Final[re.Pattern[str]] = re.compile(
    r"\A---\s*\n.*?\n---\s*(?:\n|$)", re.DOTALL
)
FENCE_OPEN_RE: Final[re.Pattern[str]] = re.compile(r"^[ \t]*(`{3,}|~{3,})(.*)$")
WIKILINK_RE: Final[re.Pattern[str]] = re.compile(r"\[\[([^\]|]+)(?:\|[^\]]+)?\]\]")
TASK_BULLET_RE: Final[re.Pattern[str]] = re.compile(r"^[-*+]\s+\[[ xX]\]\s*")
SENTENCE_SPLIT_RE: Final[re.Pattern[str]] = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9])")
WORD_RE: Final[re.Pattern[str]] = re.compile(r"\b[A-Za-z0-9']+\b")


def _strip_html_comments(text: str) -> str:
    """Linear-time HTML comment remover preserving unclosed markers."""
    out: list[str] = []
    pos = 0
    while True:
        start = text.find("<!--", pos)
        if start == -1:
            out.append(text[pos:])
            break
        end = text.find("-->", start + 4)
        if end == -1:
            out.append(text[pos:])
            break
        out.append(text[pos:start])
        out.append(" ")
        pos = end + 3
    return "".join(out)


def _strip_md_images_and_links(text: str) -> str:
    """Strip Markdown images and unwrap links with a single-pass stack."""
    n = len(text)
    removed = bytearray(n)
    diff = [0] * (n + 1)
    escaped = bytearray(n)
    brackets: list[tuple[int, int, bool]] = []
    link_frames: list[tuple[int, int, int, bool, int]] = []
    closed_candidate: tuple[int, int, bool] | None = None

    pos = 0
    while pos < n:
        ch = text[pos]
        if ch == "\\" and pos + 1 < n and text[pos + 1] in "[]!()\\":
            escaped[pos] = 1
            escaped[pos + 1] = 1
            pos += 2
            continue
        if ch == "\n":
            brackets.clear()
            link_frames.clear()
            closed_candidate = None
        elif ch == "[":
            is_image = pos > 0 and text[pos - 1] == "!" and not escaped[pos - 1]
            start = pos - 1 if is_image else pos
            brackets.append((start, pos + 1, is_image))
        elif ch == "]" and brackets:
            start, _label_start, is_image = brackets.pop()
            closed_candidate = (start, pos, is_image)
        elif ch == "(":
            if closed_candidate is not None and pos == closed_candidate[1] + 1:
                start, close, is_image = closed_candidate
                link_frames.append((start, close, pos, is_image, 1))
                closed_candidate = None
            elif link_frames:
                frame = link_frames[-1]
                link_frames[-1] = (frame[0], frame[1], frame[2], frame[3], frame[4] + 1)
        elif ch == ")" and link_frames:
            frame = link_frames[-1]
            depth = frame[4] - 1
            if depth == 0:
                start, close, paren_start, is_image, _ = frame
                link_frames.pop()
                if is_image:
                    diff[start] += 1
                    diff[pos + 1] -= 1
                else:
                    removed[start] = 1
                    removed[close] = 1
                    diff[paren_start] += 1
                    diff[pos + 1] -= 1
            else:
                link_frames[-1] = (
                    frame[0],
                    frame[1],
                    frame[2],
                    frame[3],
                    depth,
                )
        else:
            if ch not in ("\n", "]"):
                closed_candidate = None
        pos += 1

    out: list[str] = []
    active = 0
    pos = 0
    while pos < n:
        active += diff[pos]
        if active > 0 or removed[pos]:
            pos += 1
            continue
        if text[pos] == "\\" and pos + 1 < n and escaped[pos] and escaped[pos + 1]:
            pos += 1
            continue
        out.append(text[pos])
        pos += 1
    return "".join(out)


def _strip_inline_code(text: str) -> str:
    """Linear-time inline code span remover matching exact backtick run lengths."""
    out: list[str] = []
    pos = 0
    n = len(text)
    while pos < n:
        if text[pos] == "`":
            run_end = pos
            while run_end < n and text[run_end] == "`":
                run_end += 1
            delim_len = run_end - pos
            search = run_end
            matched_end = -1
            while search < n:
                nl = text.find("\n", search)
                tick = text.find("`", search)
                if tick == -1 or (nl != -1 and nl < tick):
                    break
                tick_end = tick
                while tick_end < n and text[tick_end] == "`":
                    tick_end += 1
                if tick_end - tick == delim_len:
                    matched_end = tick_end
                    break
                search = tick_end
            if matched_end != -1:
                pos = matched_end
                continue
            out.append(text[pos:run_end])
            pos = run_end
            continue
        out.append(text[pos])
        pos += 1
    return "".join(out)


def _read_bounded_utf8(path: Path, max_bytes: int = MAX_FILE_BYTES) -> str:
    """Read up to max_bytes of UTF-8 from a non-symlink regular file without TOCTOU."""
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    fd = os.open(path, flags)
    try:
        file_stat = os.fstat(fd)
        if not stat.S_ISREG(file_stat.st_mode):
            raise ValueError(f"Not a regular file: {path}")
        chunks: list[bytes] = []
        remaining = max_bytes + 1
        while remaining > 0:
            chunk = os.read(fd, min(remaining, 65536))
            if not chunk:
                break
            chunks.append(chunk)
            remaining -= len(chunk)
    finally:
        os.close(fd)
    raw = b"".join(chunks)
    if len(raw) > max_bytes:
        raise ValueError(f"File exceeds {max_bytes} byte limit: {path}")
    return raw.decode("utf-8")


def _write_file_no_follow(path: Path, content: str) -> None:
    """Write UTF-8 text refusing to follow symlinks at path."""
    path.parent.mkdir(parents=True, exist_ok=True)
    flags = (
        os.O_WRONLY
        | os.O_CREAT
        | os.O_TRUNC
        | getattr(os, "O_NOFOLLOW", 0)
        | getattr(os, "O_NONBLOCK", 0)
    )
    fd = os.open(path, flags, 0o644)
    try:
        file_stat = os.fstat(fd)
        if not stat.S_ISREG(file_stat.st_mode):
            raise ValueError(f"Output path is not a regular file: {path}")
        data = content.encode("utf-8")
        view = memoryview(data)
        written = 0
        while written < len(data):
            written += os.write(fd, view[written:])
    finally:
        os.close(fd)


def _strip_fenced_blocks(text: str) -> str:
    """Drop fenced code blocks while honoring variable fence lengths and preserving unclosed fences."""
    out_lines: list[str] = []
    pending_lines: list[str] = []
    fence_char = ""
    fence_len = 0
    for line in text.splitlines():
        match = FENCE_OPEN_RE.match(line)
        if not fence_char:
            if match:
                marker, info = match.group(1), match.group(2)
                if marker[0] == "~" or "`" not in info:
                    fence_char = marker[0]
                    fence_len = len(marker)
                    pending_lines = [line]
                    continue
            out_lines.append(line)
        else:
            pending_lines.append(line)
            if match:
                marker, info = match.group(1), match.group(2)
                if (
                    marker[0] == fence_char
                    and len(marker) >= fence_len
                    and not info.strip()
                ):
                    fence_char = ""
                    fence_len = 0
                    pending_lines = []
    if pending_lines:
        out_lines.extend(pending_lines)
    return "\n".join(out_lines)


def strip_non_prose(text: str) -> str:
    """Remove frontmatter, fenced/inline code, HTML comments, images, tables, and tasks."""
    cleaned = FRONTMATTER_RE.sub("", text)
    cleaned = _strip_fenced_blocks(cleaned)
    cleaned = _strip_html_comments(cleaned)
    cleaned = _strip_inline_code(cleaned)
    cleaned = _strip_md_images_and_links(cleaned)
    prose_lines: list[str] = []
    for line in cleaned.splitlines():
        stripped = line.lstrip()
        if stripped.startswith(("|", ">", "[^")) or TASK_BULLET_RE.match(stripped):
            continue
        prose_lines.append(line)
    joined = "\n".join(prose_lines)
    joined = WIKILINK_RE.sub(r"\1", joined)
    joined = re.sub(r"^#+\s+", "", joined, flags=re.MULTILINE)
    joined = re.sub(r"^[-*+]\s+", "", joined, flags=re.MULTILINE)
    joined = re.sub(r"\*\*([^*]+)\*\*", r"\1", joined)
    joined = re.sub(r"\*([^*]+)\*", r"\1", joined)
    return joined.strip()


def split_sentences(text: str) -> list[str]:
    """Split prose into sentences while ignoring tiny fragments."""
    return [
        segment.strip()
        for segment in SENTENCE_SPLIT_RE.split(text)
        if len(segment.strip()) > 10
    ]


def tokenize_words(text: str) -> list[str]:
    """Return lowercased word tokens."""
    return [match.lower() for match in WORD_RE.findall(text)]


def percentile(sorted_values: list[int], pct: int) -> float:
    """Compute linear-interpolated percentile for a non-empty sorted integer list."""
    if not sorted_values:
        raise ValueError("Cannot compute percentile of an empty list.")
    if len(sorted_values) == 1:
        return float(sorted_values[0])
    index = (len(sorted_values) - 1) * pct / 100
    low = int(index)
    high = min(low + 1, len(sorted_values) - 1)
    fraction = index - low
    return round(
        sorted_values[low] + (sorted_values[high] - sorted_values[low]) * fraction, 2
    )


def extract_punctuation_metrics(
    text: str, sentence_count: int, word_count: int
) -> dict[str, float]:
    """Compute punctuation density normalized by sentence or 100 words."""
    sent_denom = max(sentence_count, 1)
    word_denom = max(word_count, 1)
    dash_count = text.count("\u2014") + text.count("\u2013") + text.count(" -- ")
    return {
        "commas_per_sentence": round(text.count(",") / sent_denom, 3),
        "colons_per_100_words": round(text.count(":") / word_denom * 100, 3),
        "semicolons_per_100_words": round(text.count(";") / word_denom * 100, 3),
        "parentheticals_per_100_words": round(text.count("(") / word_denom * 100, 3),
        "dashes_per_100_words": round(dash_count / word_denom * 100, 3),
        "ellipses_per_100_words": round(text.count("...") / word_denom * 100, 3),
    }


def _collect_doc_stats(text: str) -> dict[str, Any] | None:
    prose = strip_non_prose(text)
    if len(prose) < MIN_PROSE_CHARS:
        return None
    sentences = split_sentences(prose)
    if len(sentences) < 2:
        return None
    sent_tokens = [tokens for s in sentences if (tokens := tokenize_words(s))]
    if not sent_tokens:
        return None
    sent_lengths = [len(tokens) for tokens in sent_tokens]
    openers = [tokens[0] for tokens in sent_tokens]
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", prose) if len(p.strip()) > 20]
    para_lengths = [len(toks) for p in paragraphs if (toks := tokenize_words(p))]
    words = tokenize_words(prose)
    sample = words[:TTR_WINDOW]
    ttr = (
        round(len(set(sample)) / len(sample), 3)
        if len(sample) >= TTR_MIN_WORDS
        else None
    )
    return {
        "sentence_lengths": sent_lengths,
        "paragraph_lengths": para_lengths,
        "words": words,
        "openers": openers,
        "ttr": ttr,
        "punctuation": extract_punctuation_metrics(prose, len(sent_tokens), len(words)),
    }


def _finite_float(value: Any, fallback: float, field: str) -> float:
    """Return a non-negative finite float or raise on NaN/Inf/negative/non-numeric fields."""
    raw = fallback if value is None else value
    if isinstance(raw, bool) or not isinstance(raw, (int, float)):
        raise TypeError(f"Fingerprint field '{field}' must be numeric.")
    result = float(raw)
    if not math.isfinite(result):
        raise ValueError(f"Fingerprint field '{field}' must be finite.")
    if result < 0:
        raise ValueError(f"Fingerprint field '{field}' must be non-negative.")
    return result


def build_fingerprint(corpus_path: Path) -> dict[str, Any]:
    """Index .md/.txt files under corpus_path into a voice fingerprint dict."""
    if not corpus_path.exists():
        raise FileNotFoundError(f"Corpus path not found: {corpus_path}")
    if corpus_path.is_symlink():
        raise ValueError(f"Refusing to index symlink corpus path: {corpus_path}")
    resolved_root = corpus_path.resolve()
    files = (
        [corpus_path]
        if corpus_path.is_file()
        else sorted(
            p
            for p in corpus_path.rglob("*")
            if p.suffix.lower() in SUPPORTED_EXTENSIONS
            and not p.is_symlink()
            and p.is_file()
            and p.resolve().is_relative_to(resolved_root)
        )
    )

    all_sent: list[int] = []
    all_para: list[int] = []
    all_words: list[str] = []
    all_openers: list[str] = []
    all_ttr: list[float] = []
    all_punct: list[dict[str, float]] = []
    processed = 0

    for file_path in files:
        try:
            raw = _read_bounded_utf8(file_path)
        except (OSError, UnicodeDecodeError, ValueError):
            continue
        stats = _collect_doc_stats(raw)
        if stats is None:
            continue
        all_sent.extend(stats["sentence_lengths"])
        all_para.extend(stats["paragraph_lengths"])
        all_words.extend(stats["words"])
        all_openers.extend(stats["openers"])
        all_punct.append(stats["punctuation"])
        if stats["ttr"] is not None:
            all_ttr.append(stats["ttr"])
        processed += 1

    if processed == 0 or not all_words or not all_sent:
        raise ValueError(f"No usable prose found in: {corpus_path}")

    sorted_sent = sorted(all_sent)
    freq = Counter(all_words)
    total_words = len(all_words)
    connector_rates = {
        conn: round(freq.get(conn, 0) / total_words * 1000, 2) for conn in EN_CONNECTORS
    }
    top_connectors = dict(
        sorted(connector_rates.items(), key=lambda item: (-item[1], item[0]))[:20]
    )
    content_counts = {
        word: count
        for word, count in freq.items()
        if word not in FUNCTION_WORDS and len(word) > 3 and word.isalpha()
    }
    top_content_words = dict(
        sorted(content_counts.items(), key=lambda item: (-item[1], item[0]))[:50]
    )
    avg_punct = {
        key: round(statistics.mean(item[key] for item in all_punct), 3)
        for key in all_punct[0]
    }
    return {
        "version": "1.0",
        "files_indexed": processed,
        "total_words": total_words,
        "sentence_length": {
            "mean": round(statistics.mean(all_sent), 2),
            "std": round(statistics.stdev(all_sent), 2) if len(all_sent) > 1 else 0.0,
            "p25": percentile(sorted_sent, 25),
            "p50": percentile(sorted_sent, 50),
            "p75": percentile(sorted_sent, 75),
        },
        "paragraph_length": {
            "mean": round(statistics.mean(all_para), 2) if all_para else 0.0,
            "std": round(statistics.stdev(all_para), 2) if len(all_para) > 1 else 0.0,
        },
        "punctuation": avg_punct,
        "top_connectors_per_1000_words": top_connectors,
        "top_content_words": top_content_words,
        "top_opener_words": dict(Counter(all_openers).most_common(15)),
        "avg_ttr": round(statistics.mean(all_ttr), 3) if all_ttr else 0.0,
    }


def score_draft(fingerprint: dict[str, Any], draft_text: str) -> dict[str, Any]:
    """Compare draft prose against a voice fingerprint and return a 0-100 score."""
    if not isinstance(fingerprint, dict):
        raise TypeError("Fingerprint must be a JSON object.")
    stats = _collect_doc_stats(draft_text)
    if stats is None:
        raise ValueError(
            "Draft does not contain enough prose (need >= 2 sentences and >= 100 chars)."
        )

    sent_lengths: list[int] = stats["sentence_lengths"]
    draft_sent_mean = statistics.mean(sent_lengths)
    fp_sent = fingerprint.get("sentence_length", {})
    if not isinstance(fp_sent, dict):
        raise TypeError("Fingerprint field 'sentence_length' must be an object.")
    fp_mean = _finite_float(
        fp_sent.get("mean"), draft_sent_mean, "sentence_length.mean"
    )
    fp_std = max(_finite_float(fp_sent.get("std"), 1.0, "sentence_length.std"), 1.0)
    fp_p75 = _finite_float(fp_sent.get("p75"), fp_mean, "sentence_length.p75")
    p75_limit = round(fp_p75 * 1.5, 2)
    breach_count = sum(1 for length in sent_lengths if length > p75_limit)
    sent_z = round((draft_sent_mean - fp_mean) / fp_std, 2)
    sent_score = max(0.0, 100.0 - abs(sent_z) * 25.0)

    top_connectors = fingerprint.get("top_connectors_per_1000_words", {})
    if not isinstance(top_connectors, dict):
        raise TypeError(
            "Fingerprint field 'top_connectors_per_1000_words' must be an object."
        )
    top_10 = list(top_connectors.items())[:10]
    draft_freq = Counter(stats["words"])
    draft_word_count = max(len(stats["words"]), 1)
    active_connectors: list[tuple[str, float]] = []
    for conn, raw_rate in top_10:
        rate = _finite_float(raw_rate, 0.0, f"top_connectors_per_1000_words.{conn}")
        if rate > 0:
            active_connectors.append((str(conn), rate))
    if active_connectors:
        ratios: list[float] = []
        matched_connectors = 0
        for conn, fp_rate in active_connectors:
            draft_rate = draft_freq.get(conn, 0) / draft_word_count * 1000
            if draft_rate > 0:
                matched_connectors += 1
                ratios.append(min(draft_rate / fp_rate, fp_rate / draft_rate))
            else:
                ratios.append(0.0)
        connector_score = statistics.mean(ratios) * 100.0
    else:
        matched_connectors = 0
        connector_score = 100.0

    fp_punct = fingerprint.get("punctuation", {})
    if not isinstance(fp_punct, dict):
        raise TypeError("Fingerprint field 'punctuation' must be an object.")
    draft_punct: dict[str, float] = stats["punctuation"]
    comma_delta = abs(
        draft_punct.get("commas_per_sentence", 0.0)
        - _finite_float(
            fp_punct.get("commas_per_sentence"), 0.0, "punctuation.commas_per_sentence"
        )
    )
    dash_delta = abs(
        draft_punct.get("dashes_per_100_words", 0.0)
        - _finite_float(
            fp_punct.get("dashes_per_100_words"),
            0.0,
            "punctuation.dashes_per_100_words",
        )
    )
    ellipses_delta = abs(
        draft_punct.get("ellipses_per_100_words", 0.0)
        - _finite_float(
            fp_punct.get("ellipses_per_100_words"),
            0.0,
            "punctuation.ellipses_per_100_words",
        )
    )
    punct_score = max(
        0.0, 100.0 - comma_delta * 30.0 - dash_delta * 10.0 - ellipses_delta * 10.0
    )

    overall = round(sent_score * 0.4 + connector_score * 0.35 + punct_score * 0.25)
    label = (
        "very close"
        if overall >= 80
        else "recognizable"
        if overall >= 60
        else "drifted"
    )
    return {
        "overall_score": overall,
        "interpretation": label,
        "sentence_length_mean": round(draft_sent_mean, 2),
        "fingerprint_sentence_mean": fp_mean,
        "sentence_length_z": sent_z,
        "sentence_length_ceiling": {
            "p75_limit": p75_limit,
            "breach_count": breach_count,
            "longest_sentence": max(sent_lengths),
        },
        "matched_connectors": matched_connectors,
        "total_connectors_checked": len(active_connectors),
        "connector_similarity": round(connector_score, 1),
        "punctuation_delta": {
            "commas_per_sentence": round(comma_delta, 3),
            "dashes_per_100_words": round(dash_delta, 3),
            "ellipses_per_100_words": round(ellipses_delta, 3),
        },
    }


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    index_cmd = subparsers.add_parser(
        "index", help="Build a voice fingerprint JSON file."
    )
    index_cmd.add_argument(
        "corpus", type=Path, help="File or directory of .md/.txt prose."
    )
    index_cmd.add_argument(
        "--output",
        type=Path,
        required=True,
        help="Destination path for the fingerprint JSON.",
    )

    diff_cmd = subparsers.add_parser(
        "diff", help="Score a draft against an existing voice fingerprint JSON."
    )
    diff_cmd.add_argument("fingerprint", type=Path, help="Path to fingerprint JSON.")
    diff_cmd.add_argument("draft", type=Path, help="Path to draft .md/.txt file.")
    diff_cmd.add_argument("--json", action="store_true", help="Emit JSON output.")

    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for indexing and comparing voice fingerprints."""
    args = _parse_args(argv)
    if args.command == "index":
        if args.output.is_symlink():
            print(
                f"ERROR: Refusing to overwrite symlink output: {args.output}",
                file=sys.stderr,
            )
            return 1
        try:
            fingerprint = build_fingerprint(args.corpus)
            payload = json.dumps(
                fingerprint, indent=2, ensure_ascii=False, allow_nan=False
            )
            _write_file_no_follow(args.output, payload + "\n")
        except (FileNotFoundError, OSError, TypeError, ValueError) as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
        print(
            f"Indexed {fingerprint['files_indexed']} file(s), "
            f"{fingerprint['total_words']} words -> {args.output}"
        )
        return 0

    if args.fingerprint.is_symlink() or args.draft.is_symlink():
        print("ERROR: Refusing to read symlinked input file.", file=sys.stderr)
        return 1
    if not args.fingerprint.is_file() or not args.draft.is_file():
        print("ERROR: Fingerprint or draft path not found.", file=sys.stderr)
        return 1
    try:
        fingerprint = json.loads(_read_bounded_utf8(args.fingerprint))
        draft_text = _read_bounded_utf8(args.draft)
        report = score_draft(fingerprint, draft_text)
    except (
        OSError,
        UnicodeDecodeError,
        json.JSONDecodeError,
        TypeError,
        ValueError,
    ) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(report, indent=2, allow_nan=False))
    else:
        ceiling = report["sentence_length_ceiling"]
        print(
            f"Voice similarity: {report['overall_score']}/100 "
            f"({report['interpretation']})\n"
            f"Sentence length:  {report['sentence_length_mean']} words "
            f"(profile: {report['fingerprint_sentence_mean']}, "
            f"z={report['sentence_length_z']}, "
            f"1.5xP75={ceiling['p75_limit']}, breaches={ceiling['breach_count']})\n"
            f"Connectors:       {report['matched_connectors']}/"
            f"{report['total_connectors_checked']} active matched "
            f"(ratio similarity={report['connector_similarity']}%)\n"
            f"Punctuation Δ:    "
            f"commas={report['punctuation_delta']['commas_per_sentence']}, "
            f"dashes={report['punctuation_delta']['dashes_per_100_words']}, "
            f"ellipses={report['punctuation_delta']['ellipses_per_100_words']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


__all__: list[str] = [
    "EN_CONNECTORS",
    "FUNCTION_WORDS",
    "MAX_FILE_BYTES",
    "MIN_PROSE_CHARS",
    "SUPPORTED_EXTENSIONS",
    "TTR_MIN_WORDS",
    "TTR_WINDOW",
    "build_fingerprint",
    "extract_punctuation_metrics",
    "main",
    "percentile",
    "score_draft",
    "split_sentences",
    "strip_non_prose",
    "tokenize_words",
]
