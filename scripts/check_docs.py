#!/usr/bin/env python3
"""Validate repository JSON and local Markdown links without dependencies."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote


ROOT = Path(__file__).resolve().parents[1]
MARKDOWN_LINK = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")
REQUIRED_FIXTURE_KEYS = {
    "id",
    "title",
    "user_question",
    "expected_scope",
    "sources",
    "expected_relationships",
    "required_conclusions",
    "prohibited_conclusions",
    "expected_followups",
    "expected_recovery_status",
}
REQUIRED_RESPONSE_KEYS = {
    "schema_version",
    "scope",
    "summary",
    "evidence",
    "relationships",
    "coverage",
    "warnings",
    "recommended_followups",
    "links",
    "truncated",
}


def json_files() -> list[Path]:
    return sorted(path for path in ROOT.rglob("*.json") if ".git" not in path.parts)


def markdown_files() -> list[Path]:
    return sorted(path for path in ROOT.rglob("*.md") if ".git" not in path.parts)


def load_json(path: Path, errors: list[str]) -> object | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"{path.relative_to(ROOT)}: invalid JSON: {exc}")
        return None


def walk_refs(value: object):
    if isinstance(value, dict):
        for key, child in value.items():
            if key == "$ref" and isinstance(child, str):
                yield child
            yield from walk_refs(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk_refs(child)


def check_json(errors: list[str]) -> None:
    loaded: dict[Path, object] = {}
    for path in json_files():
        value = load_json(path, errors)
        if value is not None:
            loaded[path] = value

    for path, value in loaded.items():
        for ref in walk_refs(value):
            if "://" in ref or ref.startswith("#"):
                continue
            ref_path = (path.parent / ref.split("#", 1)[0]).resolve()
            if not ref_path.exists():
                errors.append(
                    f"{path.relative_to(ROOT)}: missing local schema reference {ref}"
                )

    fixtures_dir = ROOT / "evals" / "fixtures"
    for path in sorted(fixtures_dir.glob("*.json")):
        value = loaded.get(path)
        if not isinstance(value, dict):
            continue
        missing = REQUIRED_FIXTURE_KEYS - value.keys()
        if missing:
            errors.append(
                f"{path.relative_to(ROOT)}: missing fixture keys {sorted(missing)}"
            )

    example_path = ROOT / "examples" / "change-timeline-response.json"
    example = loaded.get(example_path)
    if isinstance(example, dict):
        missing = REQUIRED_RESPONSE_KEYS - example.keys()
        if missing:
            errors.append(
                f"{example_path.relative_to(ROOT)}: missing response keys {sorted(missing)}"
            )

        evidence = example.get("evidence", [])
        evidence_ids = {
            item.get("evidence_id")
            for item in evidence
            if isinstance(item, dict) and isinstance(item.get("evidence_id"), str)
        }
        if len(evidence_ids) != len(evidence):
            errors.append(
                f"{example_path.relative_to(ROOT)}: evidence IDs must be present and unique"
            )

        for relationship in example.get("relationships", []):
            if not isinstance(relationship, dict):
                continue
            for field in ("from_evidence_id", "to_evidence_id"):
                if relationship.get(field) not in evidence_ids:
                    errors.append(
                        f"{example_path.relative_to(ROOT)}: relationship {field} "
                        f"references missing evidence {relationship.get(field)!r}"
                    )


def check_markdown_links(errors: list[str]) -> None:
    skipped_prefixes = (
        "http://",
        "https://",
        "mailto:",
        "tel:",
        "data:",
        "#",
        "observability://",
    )

    for path in markdown_files():
        text = path.read_text(encoding="utf-8")
        for raw_target in MARKDOWN_LINK.findall(text):
            target = raw_target.strip().strip("<>")
            if not target or target.startswith(skipped_prefixes):
                continue
            target = target.split("#", 1)[0]
            target = unquote(target)
            if not target:
                continue
            destination = (path.parent / target).resolve()
            if not destination.exists():
                errors.append(
                    f"{path.relative_to(ROOT)}: broken local link {raw_target}"
                )


def main() -> int:
    errors: list[str] = []
    check_json(errors)
    check_markdown_links(errors)

    if errors:
        print("Documentation checks failed:")
        for error in errors:
            print(f"- {error}")
        return 1

    print(
        f"Documentation checks passed: {len(markdown_files())} Markdown files, "
        f"{len(json_files())} JSON files."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
