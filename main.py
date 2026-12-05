#!/usr/bin/env python3
"""Aica Cutest Cat — make.fun entrypoint (standard library only).

Copies the illustration drawn at build time (entry.png, shipped in this
repository) to the graded output path: $MAKEFUN_OUTPUT_DIR/entry.png when
that variable is set, otherwise /output/entry.png.

No third-party imports: the graded sandbox runs only the standard library,
so this file must stay import-free of anything beyond os, shutil and sys.
"""

import os
import shutil
import struct
import sys

SOURCE_NAME = "entry.png"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def check_png(path):
    """Validate the copied file: PNG signature + 1024x1024 IHDR, stdlib only."""
    with open(path, "rb") as f:
        head = f.read(33)
    if len(head) < 33 or head[:8] != PNG_SIGNATURE:
        return "not a PNG file"
    if head[12:16] != b"IHDR":
        return "missing IHDR chunk"
    width, height = struct.unpack(">II", head[16:24])
    if (width, height) != (1024, 1024):
        return f"wrong size {width}x{height}, expected 1024x1024"
    return None


def output_path():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return os.path.join(out_dir, SOURCE_NAME)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)
    if not os.path.isfile(source):
        print(f"error: {source} not found", file=sys.stderr)
        return 1
    dest = output_path()
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    shutil.copyfile(source, dest)
    problem = check_png(dest)
    if problem:
        print(f"error: output failed validation: {problem}", file=sys.stderr)
        return 1
    print(f"wrote {dest} ({os.path.getsize(dest)} bytes, PNG 1024x1024)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
