#!/usr/bin/env python3
import argparse
import subprocess
import sys
from pathlib import Path


def run_step(command, cwd: Path, name: str):
    print(f"[{name}] Running: {' '.join(command)}")
    result = subprocess.run(command, cwd=str(cwd), check=False)
    if result.returncode != 0:
        print(f"[{name}] FAILED (exit code {result.returncode})")
        sys.exit(result.returncode)
    print(f"[{name}] OK")


def main():
    parser = argparse.ArgumentParser(
        description="Run global validation and Excel export in one command"
    )
    parser.add_argument(
        "--root",
        default="test-case/",
        help="Root path containing testcase markdown files (default: test-case/)",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="test-case/export.xlsx",
        help="Base output path for Excel export (default: test-case/export.xlsx)",
    )
    parser.add_argument(
        "--fixed-output",
        action="store_true",
        help="Overwrite the exact output file instead of generating timestamped files",
    )
    args = parser.parse_args()

    workspace = Path.cwd()
    validate_script = workspace / ".claude" / "skills" / "testcase-generator" / "scripts" / "validate.py"
    export_script = workspace / ".claude" / "skills" / "testcase-generator" / "scripts" / "to_excel.py"

    if not validate_script.exists() or not export_script.exists():
        print("ERROR: Missing script files under .claude/skills/testcase-generator/scripts")
        sys.exit(2)

    python_cmd = [sys.executable]

    validate_cmd = python_cmd + [
        str(validate_script),
        args.root,
        "--check-duplicates",
    ]

    export_cmd = python_cmd + [
        str(export_script),
        args.root,
        "-o",
        args.output,
    ]
    if args.fixed_output:
        export_cmd.append("--fixed-output")

    run_step(validate_cmd, workspace, "validate")
    run_step(export_cmd, workspace, "export")

    print("DONE: Validation and export completed.")


if __name__ == "__main__":
    main()
