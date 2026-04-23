#!/usr/bin/env python3
import argparse
import re
import sys
from collections import Counter
from pathlib import Path

ALLOWED_TYPES = {
    "Functional",
    "Compatibility",
    "Usability",
    "Performance",
    "Stability",
    "Security",
    "Reliability",
    "Effect (AI/Resource)",
    "Effect (Hardware Device)",
    "Maintainability",
    "Portability",
    "Tracking",
}

CASE_BLOCK_RE = re.compile(r"^##\s+\[(P[1-5])\](?:\[Negative\])?\s+(.+)$", re.MULTILINE)
FIELD_RE = re.compile(r"^\[(Test Type|Precondition|Test Steps|Expected Results)\]\s*(.*)$", re.MULTILINE)
STEP_INDEX_RE = re.compile(r"(?<![A-Za-z0-9])(\d+)\.\s")
PLACEHOLDER_RE = re.compile(r"\{[^{}]+\}")
VAGUE_EXPECTED = (
    "success",
    "error shown",
    "handled normally",
)


class ValidationError:
    def __init__(self, file_path: Path, message: str):
        self.file_path = file_path
        self.message = message

    def __str__(self):
        return f"{self.file_path}: {self.message}"


def split_cases(content: str):
    matches = list(CASE_BLOCK_RE.finditer(content))
    result = []
    for i, m in enumerate(matches):
        start = m.start()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(content)
        result.append((m.group(1), m.group(2).strip(), content[start:end]))
    return result


def parse_fields(case_text: str):
    fields = {}
    for m in FIELD_RE.finditer(case_text):
        fields[m.group(1)] = m.group(2).strip()
    return fields


def parse_step_indices(text: str):
    return [int(x) for x in STEP_INDEX_RE.findall(text)]


def has_consecutive_from_one(values):
    return values == list(range(1, len(values) + 1))


def validate_case(file_path: Path, priority: str, title: str, fields: dict):
    errors = []

    if not title.startswith("Validate"):
        errors.append(ValidationError(file_path, f"Title must start with 'Validate': {title}"))

    for required in ("Test Type", "Precondition", "Test Steps", "Expected Results"):
        if required not in fields or not fields[required]:
            errors.append(ValidationError(file_path, f"Missing required field: [{required}]"))

    test_type = fields.get("Test Type", "")
    if test_type and test_type not in ALLOWED_TYPES:
        errors.append(ValidationError(file_path, f"Invalid test type: {test_type}"))

    steps_text = fields.get("Test Steps", "")
    expected_text = fields.get("Expected Results", "")

    step_idx = parse_step_indices(steps_text)
    expected_idx = parse_step_indices(expected_text)

    if step_idx and not has_consecutive_from_one(step_idx):
        errors.append(ValidationError(file_path, f"Test step indices must start at 1 and be consecutive: {step_idx}"))

    if expected_idx and not has_consecutive_from_one(expected_idx):
        errors.append(ValidationError(file_path, f"Expected result indices must start at 1 and be consecutive: {expected_idx}"))

    if step_idx and expected_idx and len(step_idx) != len(expected_idx):
        errors.append(
            ValidationError(
                file_path,
                f"Test steps and expected results count mismatch: steps={len(step_idx)}, expected={len(expected_idx)}",
            )
        )

    for key in ("Precondition", "Test Steps", "Expected Results"):
        val = fields.get(key, "")
        if PLACEHOLDER_RE.search(val):
            errors.append(ValidationError(file_path, f"Field [{key}] contains placeholder text: {val}"))

    for vague in VAGUE_EXPECTED:
        if vague in expected_text:
            errors.append(ValidationError(file_path, f"Expected results are too vague: contains '{vague}'"))

    return errors


def validate_file(file_path: Path):
    errors = []
    content = file_path.read_text(encoding="utf-8")
    cases = split_cases(content)

    if not cases:
        errors.append(ValidationError(file_path, "No case blocks found (## [P1] Title)."))
        return errors, []

    signatures = []
    for priority, title, block in cases:
        fields = parse_fields(block)
        errors.extend(validate_case(file_path, priority, title, fields))
        signatures.append((title, fields.get("Test Steps", ""), fields.get("Expected Results", "")))

    return errors, signatures


def collect_case_files(root: Path):
    return sorted(
        p
        for p in root.rglob("*.md")
        if p.name not in {"plan.md", "all_cases.md", "index.md", "CLAUDE.md"}
    )


def check_duplicates(all_signatures, file_lookup):
    errors = []
    counter = Counter(all_signatures)
    for sig, count in counter.items():
        if count > 1:
            locations = [str(file_lookup[id(sig)][i]) for i in range(len(file_lookup[id(sig)]))]
            errors.append(f"Duplicate cases ({count}): {sig[0]} | {', '.join(locations)}")
    return errors


def main():
    parser = argparse.ArgumentParser(description="Validate testcase markdown format")
    parser.add_argument("path", nargs="?", help="Directory path for global validation")
    parser.add_argument("--single", help="Single test case markdown file")
    parser.add_argument("--check-duplicates", action="store_true")
    parser.add_argument("--duplicates-only", action="store_true")
    args = parser.parse_args()

    if not args.single and not args.path:
        print("ERROR: provide --single <file> or <path>", file=sys.stderr)
        sys.exit(2)

    files = []
    if args.single:
        fp = Path(args.single)
        if not fp.exists():
            print(f"ERROR: file not found: {fp}", file=sys.stderr)
            sys.exit(2)
        files = [fp]
    else:
        root = Path(args.path)
        if not root.exists():
            print(f"ERROR: path not found: {root}", file=sys.stderr)
            sys.exit(2)
        files = collect_case_files(root)

    all_errors = []
    all_signatures = []
    file_lookup = {}

    for file_path in files:
        errs, signs = validate_file(file_path)
        all_errors.extend(errs)
        for s in signs:
            all_signatures.append(s)
            file_lookup.setdefault(id(s), []).append(file_path)

    if args.check_duplicates or args.duplicates_only:
        title_step_expected = [(s[0], s[1], s[2]) for s in all_signatures]
        dup_counter = Counter(title_step_expected)
        for sig, cnt in dup_counter.items():
            if cnt > 1:
                all_errors.append(ValidationError(Path("test-case"), f"Duplicate cases ({cnt}): {sig[0]}"))

    if all_errors:
        print("VALIDATION_FAILED")
        for e in all_errors:
            print(f"- {e}")
        sys.exit(1)

    print("VALIDATION_OK")
    print(f"files_checked={len(files)}")


if __name__ == "__main__":
    main()
