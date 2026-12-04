#!/usr/bin/env python3
"""Sum up 4 December 2026 world news in one image.

The finished front page is shipped in this repository as entry.png
(rendered once from the verified 2-4 Dec 2026 news). This program is a
pure-stdlib copier: it copies entry.png to the grader's output path.
No third-party packages, no fonts, no network, deterministic output.

Run:  python3 main.py
"""

import os
import shutil
import sys

ENTRY_NAME = "entry.png"


def fail(msg):
    print(f"main.py: error: {msg}", file=sys.stderr)
    sys.exit(1)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, ENTRY_NAME)
    if not os.path.isfile(src):
        fail(f"source image not found: {src}")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        out_dir = os.path.expanduser(out_dir)
    elif os.path.isdir("/output"):
        out_dir = "/output"
    else:
        out_dir = os.path.join(here, "output")

    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as e:
        fail(f"cannot create output directory {out_dir}: {e}")

    dst = os.path.join(out_dir, ENTRY_NAME)
    try:
        shutil.copyfile(src, dst)
    except OSError as e:
        fail(f"cannot copy {src} to {dst}: {e}")

    try:
        os.chmod(dst, 0o644)
    except OSError as e:
        print(f"main.py: warning: cannot chmod {dst}: {e}", file=sys.stderr)

    print(f"wrote {dst}")


if __name__ == "__main__":
    main()
