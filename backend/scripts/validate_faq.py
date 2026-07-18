"""
Standalone validator for FAQ knowledge base JSON files.

Pure offline structural check — does NOT call OpenAI or Qdrant. Run this
after replacing zero_faq_ar.json with real company data, before running
scripts/ingest_faq.py.

Usage:
    cd backend
    python -m scripts.validate_faq
    python -m scripts.validate_faq --file data/knowledge_base/zero_faq_ar_official.json
"""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from pydantic import ValidationError

from app.ingestion.faq_loader import DEFAULT_FAQ_PATH
from app.schemas.knowledge import FAQEntry

RECOMMENDED_CATEGORIES = {"about", "services", "locations", "contact", "careers", "training", "events"}


def validate(file_path: Path) -> bool:
    print(f"Validating: {file_path}\n")

    if not file_path.exists():
        print(f"ERROR: file not found: {file_path}")
        return False

    with open(file_path, encoding="utf-8") as f:
        try:
            raw = json.load(f)
        except json.JSONDecodeError as exc:
            print(f"ERROR: invalid JSON — {exc}")
            return False

    if not isinstance(raw, list):
        print("ERROR: the top-level JSON structure must be an array of FAQ entry objects.")
        return False

    if len(raw) == 0:
        print("ERROR: the file contains no entries.")
        return False

    errors: list[str] = []
    warnings: list[str] = []
    valid_entries: list[FAQEntry] = []
    seen_ids: set[str] = set()
    seen_ar_questions: dict[str, str] = {}

    for i, raw_entry in enumerate(raw):
        location = raw_entry.get("id", f"index {i}") if isinstance(raw_entry, dict) else f"index {i}"

        try:
            entry = FAQEntry(**raw_entry)
        except ValidationError as exc:
            for err in exc.errors():
                field = ".".join(str(p) for p in err["loc"])
                errors.append(f"[{location}] field '{field}': {err['msg']}")
            continue

        if entry.id in seen_ids:
            errors.append(f"[{entry.id}] duplicate id — ids must be unique across the file.")
        seen_ids.add(entry.id)

        if not entry.question_ar.strip():
            errors.append(f"[{entry.id}] question_ar is empty.")
        if not entry.answer_ar.strip():
            errors.append(f"[{entry.id}] answer_ar is empty.")

        if bool(entry.question_en) != bool(entry.answer_en):
            warnings.append(
                f"[{entry.id}] only one of question_en/answer_en is set — "
                f"English version will be skipped by the loader until both are provided."
            )

        if entry.category not in RECOMMENDED_CATEGORIES:
            warnings.append(
                f"[{entry.id}] category '{entry.category}' is not one of the recommended "
                f"categories ({', '.join(sorted(RECOMMENDED_CATEGORIES))}). This is allowed, "
                f"just flagging for consistency."
            )

        for action in entry.actions:
            if action.type == "phone" and not action.value:
                errors.append(f"[{entry.id}] action of type 'phone' is missing a 'value'.")
            if action.type == "link" and not action.url:
                errors.append(f"[{entry.id}] action of type 'link' is missing a 'url'.")

            action_value = action.value or action.url
            if action_value and action_value not in entry.answer_ar:
                warnings.append(
                    f"[{entry.id}] action value '{action_value}' does not appear in answer_ar — "
                    f"the LLM only sees answer_ar as grounding text, so it may not be able to "
                    f"state this value in its generated response even though the action button "
                    f"itself will still display correctly."
                )

        normalized_q = entry.question_ar.strip()
        if normalized_q in seen_ar_questions:
            warnings.append(
                f"[{entry.id}] question_ar looks identical to [{seen_ar_questions[normalized_q]}] — "
                f"possible duplicate entry."
            )
        else:
            seen_ar_questions[normalized_q] = entry.id

        valid_entries.append(entry)

    print(f"Total entries parsed: {len(raw)}")
    print(f"Valid entries: {len(valid_entries)}")
    print(f"Errors: {len(errors)}")
    print(f"Warnings: {len(warnings)}\n")

    if errors:
        print("--- ERRORS (must fix before ingestion) ---")
        for e in errors:
            print(f"  ✗ {e}")
        print()

    if warnings:
        print("--- WARNINGS (review recommended) ---")
        for w in warnings:
            print(f"  ! {w}")
        print()

    if valid_entries:
        by_category = Counter(e.category for e in valid_entries)
        en_count = sum(1 for e in valid_entries if e.question_en and e.answer_en)
        print("--- Summary ---")
        print(f"By category: {dict(by_category)}")
        print(f"Entries with English translation: {en_count}/{len(valid_entries)}")

    return len(errors) == 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate a ZERO FAQ knowledge base JSON file.")
    parser.add_argument("--file", type=str, default=str(DEFAULT_FAQ_PATH), help="Path to the FAQ JSON file.")
    args = parser.parse_args()

    is_valid = validate(Path(args.file))

    if is_valid:
        print("\n✓ Validation passed. Safe to run scripts/ingest_faq.py.")
        sys.exit(0)
    else:
        print("\n✗ Validation failed. Fix the errors above before ingesting.")
        sys.exit(1)


if __name__ == "__main__":
    main()
