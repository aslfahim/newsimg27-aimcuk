#!/usr/bin/env python3
"""Ship the pre-rendered boarding-pass image for news-image-20261127.

The graded sandbox is a bare Python 3.13 image with no third-party
packages, so this entrypoint does no drawing at all: it only moves the
PNG that gen_image.py already rendered (entry.png, sitting next to this
file in the repository) into the output directory the grader provides.

Before writing anything it checks the file it is about to ship: the
first eight bytes must be a PNG signature, the total size must fit the
competition's one-mebibyte cap, and the width and height read out of
the IHDR chunk must each fit inside 1024 pixels. If any of those
checks fails the run exits non-zero and writes nothing, so a broken
image can never be graded as a valid entry. The copy is byte for byte,
which is what makes repeated runs produce identical output.
"""

import os
import shutil
import struct
import sys

SOURCE_NAME = "entry.png"
MAX_BYTES = 1048576
MAX_SIDE = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def read_dimensions(path):
    """Return (width, height) from a PNG's IHDR chunk, or fail loudly."""
    with open(path, "rb") as handle:
        head = handle.read(33)
    if len(head) < 33 or head[:8] != PNG_SIGNATURE:
        raise ValueError("not a PNG file: bad signature")
    if head[12:16] != b"IHDR":
        raise ValueError("not a PNG file: first chunk is not IHDR")
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    target = os.path.join(out_dir, SOURCE_NAME)

    if not os.path.isfile(source):
        print("missing %s next to main.py" % SOURCE_NAME, file=sys.stderr)
        return 1

    size = os.path.getsize(source)
    if size <= 0 or size > MAX_BYTES:
        print("entry.png is %d bytes, outside 1..%d" % (size, MAX_BYTES), file=sys.stderr)
        return 1

    width, height = read_dimensions(source)
    if width <= 0 or width > MAX_SIDE or height <= 0 or height > MAX_SIDE:
        print("entry.png is %dx%d, over the %dpx limit" % (width, height, MAX_SIDE),
              file=sys.stderr)
        return 1

    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(source, target)
    # Confirm the copy landed whole: a short write must not pass as a
    # valid entry, so compare the delivered size against the source.
    delivered = os.path.getsize(target)
    if delivered != size:
        print("copy incomplete: %d of %d bytes" % (delivered, size), file=sys.stderr)
        return 1
    print("entry.png: %d bytes, %dx%d -> %s" % (size, width, height, target))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
