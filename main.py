#!/usr/bin/env python3
"""Entry for the make.fun bounty "Sum up 3 December's world news in one image"
(https://make.fun/bounty/news-image-20261203).

Writes one image to the output path: /output/entry.png by default, or the
path in the MAKEFUN_OUTPUT environment variable when set. The image is a
newspaper front page ("THE WORLD IN ONE IMAGE", Thursday, 3 December 2026)
built from verified 3 December 2026 headlines; it is stored in this repo as
assets/entry.png and copied byte-for-byte. Standard library only, no network,
no randomness, no timestamps: repeated runs produce identical output.
"""

import os
import shutil
import sys

DEFAULT_OUTPUT = "/output/entry.png"


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "assets", "entry.png")
    output = os.environ.get("MAKEFUN_OUTPUT") or DEFAULT_OUTPUT
    parent = os.path.dirname(os.path.abspath(output))
    if parent:
        os.makedirs(parent, exist_ok=True)
    shutil.copyfile(source, output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
