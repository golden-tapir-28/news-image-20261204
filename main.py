#!/usr/bin/env python3
"""THE WORLD - Friday 4 December 2026 (news-image-20261204).

Stdlib-only entry program. It copies the locally rendered entry.png
(a 1024x1024 newspaper front page) into $MAKEFUN_OUTPUT_DIR after
validating that it is a well-formed PNG of the required size.

No network, no third-party imports: only hashlib, os, shutil, struct
and sys are used, so the program runs on the grader's Python 3.13
stdlib-only environment.
"""

import hashlib
import os
import shutil
import struct
import sys

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024  # 1 MiB


def find_entry_png():
    """Locate entry.png: $MAKEFUN_BOT_DIR first, then the directory
    holding this file, then the current working directory."""
    candidates = []
    bot_dir = os.environ.get("MAKEFUN_BOT_DIR")
    if bot_dir:
        candidates.append(os.path.join(bot_dir, "entry.png"))
    candidates.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png"))
    candidates.append(os.path.join(os.getcwd(), "entry.png"))
    seen = set()
    for path in candidates:
        if path in seen:
            continue
        seen.add(path)
        if os.path.isfile(path):
            return path
    raise FileNotFoundError(
        "entry.png not found in MAKEFUN_BOT_DIR, script directory or cwd"
    )


def validate_png(path):
    """Validate the PNG: magic bytes, IHDR size, IEND trailer, file size.
    Returns (width, height, sha256_hex). Raises ValueError on any problem."""
    with open(path, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        raise ValueError("entry.png is %d bytes, over the 1 MiB limit" % len(data))
    if data[:8] != PNG_MAGIC:
        raise ValueError("entry.png does not start with the PNG magic bytes")
    if len(data) < 8 + 25:
        raise ValueError("entry.png is too short to contain an IHDR chunk")
    ihdr_len = struct.unpack(">I", data[8:12])[0]
    ihdr_type = data[12:16]
    if ihdr_type != b"IHDR" or ihdr_len != 13:
        raise ValueError("entry.png has no valid IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            "entry.png is %dx%d, expected %dx%d"
            % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT)
        )
    bit_depth = data[24]
    color_type = data[25]
    if bit_depth != 8 or color_type not in (2, 6):
        raise ValueError(
            "entry.png has bit depth %d and color type %d, expected 8-bit RGB/RGBA"
            % (bit_depth, color_type)
        )
    if data[-12:] != b"\x00\x00\x00\x00IEND\xaeB`\x82":
        raise ValueError("entry.png has no valid IEND trailer")
    digest = hashlib.sha256(data).hexdigest()
    return width, height, digest


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    src = find_entry_png()
    width, height, digest = validate_png(src)
    if os.path.exists(out_dir) and not os.path.isdir(out_dir):
        raise ValueError("MAKEFUN_OUTPUT_DIR %r exists and is not a directory" % out_dir)
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    with open(dst, "rb") as fh:
        copied = fh.read()
    if hashlib.sha256(copied).hexdigest() != digest:
        raise ValueError("copied entry.png does not match the source bytes")
    if len(copied) > MAX_BYTES:
        raise ValueError("copied entry.png exceeds the 1 MiB limit")
    print("OK: entry.png %dx%d %d bytes sha256=%s -> %s"
          % (width, height, len(copied), digest, dst))
    return 0


if __name__ == "__main__":
    sys.exit(main())
