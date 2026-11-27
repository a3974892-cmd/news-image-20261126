#!/usr/bin/env python3
"""Deliver the finished front page for Thursday 26 November 2026.

The picture itself -- "THE WORLD", six stories from 26 November 2026 --
is already rendered and stored beside this script as entry.png. This
program only moves that file into the output directory, after checking
it is a small, reasonably sized PNG.

It uses nothing but the standard library, so it runs in a bare
python:3.13 container with no third-party packages installed.

Usage: python3 main.py
"""

import os
import shutil
import struct
import sys

MAX_BYTES = 1 << 20
MAX_SIDE = 1024
SOURCE_NAME = "entry.png"


def source_path():
    folder = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(folder, SOURCE_NAME)


def destination_path():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return os.path.join(out_dir, SOURCE_NAME)


def png_dimensions(path):
    with open(path, "rb") as handle:
        header = handle.read(33)
    if len(header) < 33 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file: %s" % path)
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def fail(message):
    print("error: %s" % message, file=sys.stderr)
    sys.exit(1)


def main():
    src = source_path()
    if not os.path.isfile(src):
        fail("missing bundled image: %s" % src)
    size = os.path.getsize(src)
    if size > MAX_BYTES:
        fail("bundled image is %d bytes, over the 1 MiB limit" % size)
    try:
        width, height = png_dimensions(src)
    except (OSError, ValueError) as exc:
        fail(str(exc))
    if width > MAX_SIDE or height > MAX_SIDE:
        fail("bundled image is %dx%d, over the 1024x1024 limit" % (width, height))
    dst = destination_path()
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)
    print("wrote %s (%dx%d, %d bytes)" % (dst, width, height, size))


if __name__ == "__main__":
    main()
