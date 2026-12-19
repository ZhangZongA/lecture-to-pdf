#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fetch Bilibili metadata and optional 360p download URL."""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request

UA = "Mozilla/5.0"
API_VIEW = "https://api.bilibili.com/x/web-interface/view?bvid={bvid}"
API_PLAY = (
    "https://api.bilibili.com/x/player/playurl?bvid={bvid}&cid={cid}&qn=16&fnval=1"
)


def get_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def normalize_bvid(text: str) -> str:
    m = re.search(r"(BV[\w]+)", text, re.I)
    if not m:
        raise SystemExit(f"Cannot find BVxxxx in: {text}")
    return m.group(1)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bvid_or_url", help="BVxxxx or bilibili / b23 URL text")
    parser.add_argument(
        "--playurl",
        action="store_true",
        help="Also print 360p stream URL (expires quickly)",
    )
    args = parser.parse_args()
    bvid = normalize_bvid(args.bvid_or_url)
    data = get_json(API_VIEW.format(bvid=bvid)).get("data") or {}
    out = {
        "bvid": bvid,
        "title": data.get("title"),
        "aid": data.get("aid"),
        "cid": data.get("cid"),
        "duration": data.get("duration"),
        "owner": (data.get("owner") or {}).get("name"),
        "pages": [
            {"page": p.get("page"), "cid": p.get("cid"), "part": p.get("part")}
            for p in data.get("pages") or []
        ],
    }
    if args.playurl:
        cid = out["cid"]
        play = get_json(API_PLAY.format(bvid=bvid, cid=cid)).get("data") or {}
        durl = play.get("durl") or []
        out["stream_url"] = (durl[0].get("url") if durl else None)
        out["quality"] = play.get("quality")
    json.dump(out, sys.stdout, ensure_ascii=False, indent=2)
    print()


if __name__ == "__main__":
    main()
