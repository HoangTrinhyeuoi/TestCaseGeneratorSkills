#!/usr/bin/env python3
import argparse
import re
from datetime import datetime
from pathlib import Path

try:
    from openpyxl import Workbook
except ImportError as exc:
    raise SystemExit(
        "Missing dependency: openpyxl. Install with: uv pip install openpyxl"
    ) from exc

CASE_BLOCK_RE = re.compile(r"^##\s+\[(P[1-5])\](\[Negative\])?\s+(.+)$", re.MULTILINE)
FIELD_RE = re.compile(r"^\[(Test Type|Precondition|Test Steps|Expected Results)\]\s*(.*)$", re.MULTILINE)


def split_cases(content: str):
    matches = list(CASE_BLOCK_RE.finditer(content))
    result = []
    for i, m in enumerate(matches):
        start = m.start()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(content)
        result.append((m.group(1), bool(m.group(2)), m.group(3).strip(), content[start:end]))
    return result


def parse_fields(case_text: str):
    fields = {}
    for m in FIELD_RE.finditer(case_text):
        fields[m.group(1)] = m.group(2).strip()
    return fields


def collect_files(input_path: Path):
    if input_path.is_file():
        return [input_path]
    return sorted(
        p
        for p in input_path.rglob("*.md")
        if p.name not in {"plan.md", "all_cases.md", "index.md", "CLAUDE.md"}
    )


def infer_item_and_point(file_path: Path):
    point = file_path.stem
    item = file_path.parent.name
    return item, point


def build_output_path(requested_output: Path, fixed_output: bool) -> Path:
    suffix = requested_output.suffix or ".xlsx"
    base = requested_output.with_suffix(suffix)
    if fixed_output:
        return base

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    return base.with_name(f"{base.stem}_{ts}{base.suffix}")


def main():
    parser = argparse.ArgumentParser(description="Export testcase markdown to Excel")
    parser.add_argument("input", help="Directory or markdown file")
    parser.add_argument("-o", "--output", required=True, help="Output .xlsx path")
    parser.add_argument(
        "--fixed-output",
        action="store_true",
        help="Write exactly to --output (overwrite if file exists)",
    )
    args = parser.parse_args()

    input_path = Path(args.input)
    output = build_output_path(Path(args.output), args.fixed_output)
    files = collect_files(input_path)

    wb = Workbook()
    ws = wb.active
    ws.title = "testcases"
    ws.append([
        "ITEM",
        "POINT",
        "Priority",
        "Reverse",
        "Title",
        "TestType",
        "Precondition",
        "Steps",
        "Expected",
        "SourceFile",
    ])

    rows = 0
    for file_path in files:
        content = file_path.read_text(encoding="utf-8")
        item, point = infer_item_and_point(file_path)
        for priority, reverse, title, block in split_cases(content):
            fields = parse_fields(block)
            ws.append(
                [
                    item,
                    point,
                    priority,
                    "Y" if reverse else "N",
                    title,
                    fields.get("Test Type", ""),
                    fields.get("Precondition", ""),
                    fields.get("Test Steps", ""),
                    fields.get("Expected Results", ""),
                    str(file_path),
                ]
            )
            rows += 1

    output.parent.mkdir(parents=True, exist_ok=True)
    wb.save(output)

    print("EXPORT_OK")
    print(f"rows={rows}")
    print(f"output={output}")


if __name__ == "__main__":
    main()
