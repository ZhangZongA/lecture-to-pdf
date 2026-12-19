#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Download a Bilibili playurl stream with required Referer."""
from __future__ import annotations

import argparse
import urllib.request
from pathlib import Path

UA = "Mozilla/5.0"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("url", help="durl stream URL from playurl API")
    ap.add_argument("-o", "--output", type=Path, default=Path("video.mp4"))
    args = ap.parse_args()
    req = urllib.request.Request(
        args.url,
        headers={
            "User-Agent": UA,
            "Referer": "https://www.bilibili.com",
        },
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(req, timeout=120) as resp, open(args.output, "wb") as f:
        while True:
            chunk = resp.read(1024 * 256)
            if not chunk:
                break
            f.write(chunk)
    print(f"OK: {args.output} ({args.output.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
