#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

Ships the finished entry image by copying entry.png (kept next to this
script) into the directory named by MAKEFUN_OUTPUT_DIR.
"""

import hashlib
import os
import shutil
import sys
from pathlib import Path


def main() -> int:
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    if not source.is_file():
        print(f"missing entry image: {source}", file=sys.stderr)
        return 1

    # Guard: refuse to ship anything that is not a real PNG under 1 MiB,
    # so a truncated or swapped asset fails loudly instead of silently.
    with source.open("rb") as fh:
        signature = fh.read(8)
    if signature != b"\x89PNG\r\n\x1a\n":
        print("entry.png is not a PNG file", file=sys.stderr)
        return 1
    if source.stat().st_size >= 1024 * 1024:
        print("entry.png must stay under 1 MiB", file=sys.stderr)
        return 1

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "out"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    shutil.copyfile(source, target)
    # Verify the copy is byte-identical; a partial write must not pass.
    src_sha = hashlib.sha256(source.read_bytes()).hexdigest()
    dst_sha = hashlib.sha256(target.read_bytes()).hexdigest()
    if src_sha != dst_sha:
        print("copy verification failed: sha256 mismatch", file=sys.stderr)
        return 1
    print(f"wrote {target} ({target.stat().st_size} bytes) sha256={dst_sha}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
