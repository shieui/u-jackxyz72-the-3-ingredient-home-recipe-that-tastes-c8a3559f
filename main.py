#!/usr/bin/env python3
"""Write one 3-ingredient recipe line to <output>/entry.txt.

Deterministic, stdlib only, no network, no external binaries.

The entry line is validated before anything is written: it must be a
single line of 1-200 non-whitespace characters. The output directory
defaults to /output and can be overridden with MAKEFUN_OUTPUT_DIR.
After writing, the file is read back and checked byte-for-byte against
the validated line; any mismatch is a hard failure.
"""

import os
import sys

LINE = (
    "Toss hot spaghetti in browned butter, shower with Parmesan, "
    "finish with flaky salt \u2014 nutty, silky, tastes like a $30 plate "
    "at a white-tablecloth trattoria."
)

MAX_CHARS = 200


def validate(line: str) -> str:
    """Fail loudly unless the entry line is one valid line of 1-200 chars."""
    if not isinstance(line, str):
        raise ValueError("entry line must be a string")
    if not line.strip():
        raise ValueError("entry line must not be empty or whitespace only")
    if "\n" in line or "\r" in line:
        raise ValueError("entry line must be a single line")
    if len(line) > MAX_CHARS:
        raise ValueError(
            f"entry line is {len(line)} characters, over the {MAX_CHARS} limit"
        )
    return line


def output_dir() -> str:
    """Resolve the output directory, honoring MAKEFUN_OUTPUT_DIR."""
    override = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    return override or "/output"


def write_and_verify(line: str, directory: str) -> str:
    """Write the line and read it back; fail unless it is byte-identical."""
    os.makedirs(directory, exist_ok=True)
    path = os.path.join(directory, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(line)
    with open(path, "rb") as f:
        written = f.read()
    if written != line.encode("utf-8"):
        raise ValueError(
            f"read-back mismatch: {path} does not match the entry line"
        )
    return path


def main() -> int:
    try:
        line = validate(LINE)
        path = write_and_verify(line, output_dir())
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"wrote {len(line)} characters to {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
