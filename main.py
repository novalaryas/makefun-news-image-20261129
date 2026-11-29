#!/usr/bin/env python3
"""Copy the prebuilt image.png beside this file to the output directory.

The make.fun program contract: write entry.png into MAKEFUN_OUTPUT_DIR
(default /output), byte-for-byte identical to image.png.
"""
import os
import shutil
from pathlib import Path


def main():
    src = Path(__file__).resolve().parent / "image.png"
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, out_dir / "entry.png")


if __name__ == "__main__":
    main()
