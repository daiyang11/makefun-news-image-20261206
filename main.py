#!/usr/bin/env python3
"""make.fun entry: copy the pre-rendered news image to the output directory.

Standard library only. No image generation happens here: output/entry.png
was rendered at build time by generate.py (Pillow) and is shipped in the repo.
"""

import hashlib
import os
import struct
import sys

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def png_dimensions(data):
    """Return (width, height) from the IHDR chunk, or None if malformed."""
    # PNG layout: 8-byte signature, then 4-byte length, 4-byte "IHDR",
    # then 13 bytes of IHDR data starting with width and height (big-endian).
    if len(data) < 33 or data[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "output", "entry.png")

    with open(src, "rb") as f:
        data = f.read()
    if not data.startswith(PNG_MAGIC):
        print("error: entry.png is not a valid PNG", file=sys.stderr)
        return 1
    dims = png_dimensions(data)
    if dims is None:
        print("error: entry.png has no valid IHDR chunk", file=sys.stderr)
        return 1
    if dims != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        print(
            f"error: entry.png is {dims[0]}x{dims[1]}, "
            f"expected {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}",
            file=sys.stderr,
        )
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        out_dir = "/output" if os.path.isdir("/output") else os.path.join(here, "output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    with open(dst, "wb") as f:
        f.write(data)

    digest = hashlib.sha256(data).hexdigest()
    print(f"wrote {dst} ({len(data)} bytes, sha256={digest})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
