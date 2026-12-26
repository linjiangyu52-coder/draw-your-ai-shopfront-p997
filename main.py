#!/usr/bin/env python3
"""Entry program: write the shopfront picture to /output/entry.png.

'RAIN BY THE CAN, No. 12' is drawn by draw_shop.py (kept in this
repository, Pillow, rendered at 3x and downscaled) and committed as
entry.png at exactly 600x800. This program copies that picture to the
output path the harness reads, checking first that the source is a whole
PNG within the size gate so a corrupt checkout fails loudly instead of
submitting a broken image.
"""
import os
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576


def find_picture() -> Path:
    for candidate in (HERE / "entry.png", Path.cwd() / "entry.png"):
        if candidate.is_file():
            return candidate
    raise FileNotFoundError("entry.png not found next to main.py or in cwd")


def check_png(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    if not data.startswith(PNG_MAGIC):
        raise ValueError(f"{path} is not a PNG")
    if len(data) > MAX_BYTES:
        raise ValueError(f"{path} is {len(data)} bytes, over the 1 MiB gate")
    width, height = struct.unpack(">II", data[16:24])   # IHDR dimensions
    if (width, height) != (600, 800):
        raise ValueError(f"{path} is {width}x{height}, expected 600x800")
    return width, height


def main() -> int:
    source = find_picture()
    width, height = check_png(source)
    out = Path(os.environ.get("ENTRY_OUTPUT", "/output/entry.png"))
    out.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, out)
    print(f"wrote {out} ({width}x{height}, {out.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
