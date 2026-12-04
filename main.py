#!/usr/bin/env python3
"""news-image-20261203 entrypoint (Python 3.13, standard library only).

The entry image is rendered ahead of time by build.py and shipped in this
repository as entry.png. This program copies it, byte for byte, to the
output directory the grader provides. No network, no clock, no randomness:
both runs write the same bytes.
"""
import os
import shutil


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)


if __name__ == "__main__":
    main()
