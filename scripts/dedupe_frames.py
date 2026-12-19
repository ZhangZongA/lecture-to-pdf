#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dedupe ffmpeg frames; optionally keep only frames where top band changes."""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image


def phash(im: Image.Image, size: int = 16) -> str:
    gray = im.convert("L").resize((size, size))
    px = list(gray.getdata())
    avg = sum(px) / len(px)
    return "".join("1" if p >= avg else "0" for p in px)


def hamming(a: str, b: str) -> int:
    return sum(x != y for x, y in zip(a, b))


def mean_luma(im: Image.Image) -> float:
    small = im.convert("L").resize((64, 36))
    data = list(small.getdata())
    return sum(data) / len(data)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("frames_dir", type=Path, help="Directory of f_*.jpg")
    ap.add_argument("out_dir", type=Path, help="Output unique frames")
    ap.add_argument("--hamming", type=int, default=18, help="Min hash distance")
    ap.add_argument("--min-mean", type=float, default=40, help="Skip near-black")
    ap.add_argument(
        "--top-band",
        type=float,
        default=0.0,
        help="If >0, also emit problem-stem changes using top fraction (e.g. 0.3)",
    )
    ap.add_argument("--fps-interval", type=float, default=8.0, help="Seconds per frame index")
    args = ap.parse_args()

    files = sorted(args.frames_dir.glob("*.jpg")) + sorted(args.frames_dir.glob("*.png"))
    args.out_dir.mkdir(parents=True, exist_ok=True)
    kept: list[Path] = []
    last_hash: str | None = None

    for i, f in enumerate(files):
        im = Image.open(f)
        h = phash(im)
        if mean_luma(im) < args.min_mean:
            continue
        if last_hash is None or hamming(h, last_hash) >= args.hamming:
            ts = int(i * args.fps_interval)
            hh, rem = divmod(ts, 3600)
            mm, ss = divmod(rem, 60)
            dest = args.out_dir / f"{len(kept):03d}_t{hh:02d}{mm:02d}{ss:02d}_{f.name}"
            im.save(dest, quality=85)
            kept.append(dest)
            last_hash = h

    print(f"unique frames: {len(kept)} -> {args.out_dir}")

    if args.top_band > 0:
        stem_dir = args.out_dir.parent / (args.out_dir.name + "_stems")
        stem_dir.mkdir(parents=True, exist_ok=True)
        prev = None
        n = 0
        for f in sorted(args.out_dir.glob("*.jpg")):
            im = Image.open(f)
            w, h = im.size
            top = im.crop((0, 0, w, int(h * args.top_band))).convert("L").resize((256, 80))
            raw = bytes(top.getdata())
            if prev is None:
                im.save(stem_dir / f"{n:03d}_{f.name}", quality=90)
                n += 1
                prev = raw
                continue
            diff = sum(abs(a - b) for a, b in zip(raw, prev)) / len(raw)
            if diff > 10:
                im.save(stem_dir / f"{n:03d}_{f.name}", quality=90)
                n += 1
                prev = raw
        print(f"stem-change frames: {n} -> {stem_dir}")


if __name__ == "__main__":
    main()
