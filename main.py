#!/usr/bin/env python3
"""Entry point for "RAIN BY THE CAN, No. 12".

Copies the shopfront picture drawn by draw_shop.py (entry.png, next to
this file) to /output/entry.png. The destination can be overridden with
the ENTRY_OUTPUT environment variable (used for local testing).

Before copying, the picture is validated: it must be a real PNG
(magic bytes), non-trivial in size, and exactly 600x800 pixels.
"""
import os
import shutil
import struct
import sys

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 600
EXPECTED_HEIGHT = 800
MIN_BYTES = 10_000


def validate_png(path: str) -> tuple[int, int, int]:
    """Return (width, height, size_bytes) or raise ValueError."""
    with open(path, "rb") as fh:
        data = fh.read()
    size = len(data)
    if size < MIN_BYTES:
        raise ValueError(f"{path} is only {size} bytes; expected a real drawing")
    if not data.startswith(PNG_MAGIC):
        raise ValueError(f"{path} does not start with the PNG magic bytes")
    # IHDR is the first chunk: 8 magic + 4 length + 4 type, then
    # width and height as big-endian uint32.
    if data[12:16] != b"IHDR":
        raise ValueError(f"{path} has no IHDR chunk where one belongs")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            f"{path} is {width}x{height}; expected "
            f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
        )
    return width, height, size


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    destination = os.environ.get("ENTRY_OUTPUT", "/output/entry.png")
    try:
        width, height, size = validate_png(source)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    dest_dir = os.path.dirname(os.path.abspath(destination))
    os.makedirs(dest_dir, exist_ok=True)
    shutil.copyfile(source, destination)
    # Re-validate the copy so a truncated write cannot pass silently.
    validate_png(destination)
    print(f"wrote {destination} ({width}x{height}, {size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
