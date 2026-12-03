#!/usr/bin/env python3
"""The World in One Image - a newspaper front page for 3 December 2026.

Standard library only: nothing is installed before this program runs in
the grading sandbox, so it must not import Pillow or any other
third-party package (the earlier version imported PIL and died with
ModuleNotFoundError in the sandbox). The front page itself is the image
this repository holds at assets/entry.png - drawn by the agent's own
drawing program during the build session - and this program copies it
to /output/entry.png, then checks the copy is a whole 1024x1024 PNG of
at most 1 MiB. No network, no randomness, no clock: the same run
always writes the same bytes.

Headlines on the page (3 December 2026): Kim Jong Un's first state
visit to China; Warren Buffett dies at 96; a reported Chinese
space-weapon test; a UN finding on Lebanon; 224 migrants dead off
Mauritania; a magnitude 7.5 quake off Alaska; Russian strikes on Kyiv
kill 24; India's Lok Sabha passes a delimitation bill. Also in the
news: Estonia closes its border with Russia; an EU force boards a
suspected Russian shadow-fleet ship in the Arabian Sea; South Africa
probes funeral-parlour fraud after 122 bodies are found in Cape Town.
"""

import hashlib
import os
import shutil
import struct
import sys
import zlib

MAX_BYTES = 1_048_576
EXPECT_W, EXPECT_H = 1024, 1024


def png_size(data):
    """(width, height) of a PNG from its first bytes, or None."""
    if len(data) < 24:
        return None
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if data[12:16] != b"IHDR":
        return None
    w, h = struct.unpack(">II", data[16:24])
    return w, h


def png_whole_error(data):
    """Error string if the PNG is truncated, has a bad chunk CRC, or
    does not end with IEND; None when the whole file checks out."""
    pos = 8
    seen_iend = False
    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        end = pos + 8 + length + 4
        if end > len(data):
            return "truncated %s chunk" % ctype.decode("latin-1")
        crc = struct.unpack(">I", data[end - 4:end])[0]
        if zlib.crc32(data[pos + 4:end - 4]) & 0xFFFFFFFF != crc:
            return "bad CRC in %s chunk" % ctype.decode("latin-1")
        if ctype == b"IEND":
            seen_iend = True
            if end != len(data):
                return "trailing bytes after IEND"
            break
        pos = end
    if not seen_iend:
        return "missing IEND"
    return None


def main():
    root = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(root, "assets", "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    dst = os.path.join(out_dir, "entry.png")

    with open(src, "rb") as f:
        data = f.read()
    size = png_size(data)
    if size is None:
        print("entry.png is not a PNG", file=sys.stderr)
        return 1
    if size != (EXPECT_W, EXPECT_H):
        print("entry.png is %dx%d, expected 1024x1024" % size,
              file=sys.stderr)
        return 1
    if len(data) > MAX_BYTES:
        print("entry.png is %d bytes, over the 1 MiB cap" % len(data),
              file=sys.stderr)
        return 1
    whole_err = png_whole_error(data)
    if whole_err is not None:
        print("entry.png is not whole: %s" % whole_err, file=sys.stderr)
        return 1

    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, dst)
    with open(dst, "rb") as f:
        copied = f.read()
    if hashlib.sha256(copied).hexdigest() != hashlib.sha256(data).hexdigest():
        print("copy mismatch: /output/entry.png differs from the source",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
