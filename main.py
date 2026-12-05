#!/usr/bin/env python3
"""Entrypoint for the 5 December 2026 news image.

In the judge environment this program does exactly one thing: it copies
the pre-rendered front page, entry.png, sitting beside this file, to
$MAKEFUN_OUTPUT_DIR/entry.png. It never draws anything, never touches
the network, and never writes into the repository directory.

Guards: refuse (stderr + exit 1) when the picture is missing, when its
first eight bytes are not the PNG signature, when it is over 1 MiB, or
when it is wider or taller than 1024 pixels.
"""
import os
import shutil
import struct
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
BYTE_LIMIT = 1_048_576
SIDE_LIMIT = 1024


def refuse(message):
    print(f"main.py: refusing: {message}", file=sys.stderr)
    return 1


def hand_over():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    if not os.path.isfile(source):
        return refuse("entry.png is missing beside main.py")
    with open(source, "rb") as handle:
        head = handle.read(33)
    if head[:8] != PNG_SIGNATURE:
        return refuse("entry.png is not a PNG file")
    size = os.path.getsize(source)
    if size > BYTE_LIMIT:
        return refuse(f"entry.png is {size} bytes, over the 1 MiB limit")
    width, height = struct.unpack(">II", head[16:24])
    if width > SIDE_LIMIT or height > SIDE_LIMIT:
        return refuse(f"entry.png is {width}x{height}, over 1024x1024")
    target_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    if not target_dir:
        return refuse("MAKEFUN_OUTPUT_DIR is not set")
    os.makedirs(target_dir, exist_ok=True)
    shutil.copyfile(source, os.path.join(target_dir, "entry.png"))
    print(f"main.py: copied entry.png ({width}x{height}, {size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(hand_over())
