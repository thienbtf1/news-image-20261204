"""make.fun news-image-20261204 entry: copy the rendered front page to /output/entry.png.

Standard library only. The image is made ahead of time by render.py (Pillow) and committed as entry.png,
so both grader runs write exactly the same bytes. Locally: mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def png_size(path):
    with open(path, "rb") as fh:
        head = fh.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", head[16:24])


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    dst = os.path.join(OUT_DIR, "entry.png")
    shutil.copyfile(SRC, dst)
    size = png_size(dst)
    nbytes = os.path.getsize(dst)
    if size is None or size[0] > 1024 or size[1] > 1024 or nbytes > 1048576:
        print(f"warning: entry.png may fail the gate: size={size} bytes={nbytes}", file=sys.stderr)


if __name__ == "__main__":
    main()
