#!/usr/bin/env python3
"""Leaning Loaf — a flour-dusted kitchen robot counterbalances its
hilariously lopsided sourdough loaf, chest out and proud.

Writes the bundled 1024x1024 picture to /output/entry.png
(or $MAKEFUN_OUTPUT_DIR/entry.png when that override is set).
Standard library only; no network.
"""

import os
import shutil
import struct
import sys
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_SIZE = (1024, 1024)
MAX_BYTES = 1_048_576  # 1 MiB gate


def validate_png(path: Path) -> None:
    """Fail loudly unless `path` is a whole 1024x1024 PNG under 1 MiB."""
    data = path.read_bytes()
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.png is {len(data)} bytes, over the 1 MiB gate")
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("entry.png does not start with the PNG signature")
    # IHDR is the first chunk: length(4) type(4) width(4) height(4)
    if data[12:16] != b"IHDR":
        raise ValueError("entry.png first chunk is not IHDR")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != EXPECTED_SIZE:
        raise ValueError(f"entry.png is {width}x{height}, expected 1024x1024")
    if b"IEND" not in data[-32:]:
        raise ValueError("entry.png has no IEND trailer; file looks truncated")


def main() -> int:
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    if not source.is_file():
        print(f"missing bundled image: {source}", file=sys.stderr)
        return 1
    validate_png(source)

    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / "entry.png"
    # Copy via a temp sibling and atomically replace, so a run cut short
    # mid-copy never leaves a truncated image for the gate to judge.
    staging = output_dir / ".entry.png.tmp"
    shutil.copyfile(source, staging)
    validate_png(staging)
    os.replace(staging, destination)
    validate_png(destination)
    print(f"wrote {destination} ({destination.stat().st_size} bytes, 1024x1024)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
