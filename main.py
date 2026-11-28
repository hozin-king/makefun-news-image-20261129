"""Entrypoint for the 28 November 2026 broadsheet: place entry.png in the
output directory the grader reads from.

Standard library only. No network, no randomness: every run writes the
same bytes, so the two grading runs agree.
"""

import os
import sys
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024
SOURCE_NAME = "entry.png"


def load_entry() -> bytes:
    """Read the front page shipped beside this file and validate it."""
    path = Path(__file__).resolve().parent / SOURCE_NAME
    blob = path.read_bytes()
    if not blob.startswith(PNG_MAGIC):
        raise SystemExit(f"{SOURCE_NAME}: not a PNG file")
    if len(blob) > MAX_BYTES:
        raise SystemExit(f"{SOURCE_NAME}: {len(blob)} bytes, over the limit")
    return blob


def main() -> int:
    blob = load_entry()
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / SOURCE_NAME
    target.write_bytes(blob)
    print(f"{SOURCE_NAME} ({len(blob)} bytes) -> {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
