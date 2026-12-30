#!/usr/bin/env python3
"""The Oath: one image of a cat who definitely didn't touch the sofa.

The shipped JPEG is the whole entry: an orange tabby raises one paw like
it is swearing an oath, eyes wide with innocence, while the mustard sofa
behind it is torn open, stuffing trails across the rug to the cat, and
more stuffing clings to its chest, whiskers and raised paw.

This program validates the image against the bounty's gate (a whole
JPEG, at most 1 MiB) and writes it to /output/entry.png, falling back to
a local output/ directory when /output is not writable.
"""

import os
import shutil
import sys

MAX_BYTES = 1_048_576
HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "innocent-cat.jpg")


def check_jpeg(path):
    """Return the file size, raising ValueError if it is not a whole JPEG."""
    size = os.path.getsize(path)
    if size == 0 or size > MAX_BYTES:
        raise ValueError(f"image is {size} bytes, gate allows 1..{MAX_BYTES}")
    with open(path, "rb") as fh:
        head = fh.read(2)
        fh.seek(-2, os.SEEK_END)
        tail = fh.read(2)
    if head != b"\xff\xd8" or tail != b"\xff\xd9":
        raise ValueError("image is not a whole JPEG (missing SOI/EOI markers)")
    width, height = jpeg_dimensions(path)
    if width > 1024 or height > 1024:
        raise ValueError(f"image is {width}x{height}, gate allows at most 1024x1024")
    return size


def jpeg_dimensions(path):
    """Read (width, height) from the JPEG start-of-frame segment."""
    with open(path, "rb") as fh:
        data = fh.read()
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0/SOF1/SOF2 carry the frame size
            height = int.from_bytes(data[i + 5 : i + 7], "big")
            width = int.from_bytes(data[i + 7 : i + 9], "big")
            return width, height
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        i += 2 + int.from_bytes(data[i + 2 : i + 4], "big")
    raise ValueError("no JPEG start-of-frame segment found")


def output_path():
    if os.path.isdir("/output") and os.access("/output", os.W_OK):
        return "/output/entry.png"
    local = os.path.join(os.getcwd(), "output")
    os.makedirs(local, exist_ok=True)
    return os.path.join(local, "entry.png")


def main():
    size = check_jpeg(SOURCE)
    dest = output_path()
    shutil.copyfile(SOURCE, dest)
    print(f"wrote {dest} ({size} bytes): the cat swears it never touched it")
    return 0


if __name__ == "__main__":
    sys.exit(main())
