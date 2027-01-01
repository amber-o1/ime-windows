#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fetch a single missing chunk of wanxiang model from alternate mirrors and finalize the file."""
import os
import sys
import time
import urllib.request

PART = r"E:\WorkBuddyData\2026-12-31-10-48-41\ime-m4\models\wanxiang-lts-zh-hans.gram.part"
OUT = r"E:\WorkBuddyData\2026-12-31-10-48-41\ime-m4\models\wanxiang-lts-zh-hans.gram"
OFF, END = 353370112, 354418687
LEN = END - OFF + 1
URLS = [
    "https://github.com/amzxyz/RIME-LMDG/releases/download/LTS/wanxiang-lts-zh-hans.gram",
    "https://gh-proxy.com/https://github.com/amzxyz/RIME-LMDG/releases/download/LTS/wanxiang-lts-zh-hans.gram",
    "https://ghproxy.net/https://github.com/amzxyz/RIME-LMDG/releases/download/LTS/wanxiang-lts-zh-hans.gram",
]


def check_all_nonzero():
    CH = 1 << 20
    total = os.path.getsize(PART)
    miss = []
    with open(PART, "rb") as f:
        for i, o in enumerate(range(0, total, CH)):
            f.seek(o)
            n = min(CH, total - o)
            if f.read(n).count(0) == n:
                miss.append(i)
    return miss


def main():
    deadline = time.time() + 20 * 60
    while time.time() < deadline:
        for u in URLS:
            try:
                req = urllib.request.Request(u)
                req.add_header("Range", "bytes=%d-%d" % (OFF, END))
                req.add_header("User-Agent", "curl/8.4.0")
                with urllib.request.urlopen(req, timeout=45) as r:
                    b = r.read(LEN)
                if len(b) == LEN and b.count(0) != LEN:
                    with open(PART, "r+b") as f:
                        f.seek(OFF)
                        f.write(b)
                    print("chunk written via", u[:60], "nonzero", sum(1 for x in b if x), flush=True)
                    time.sleep(1)
                    miss = check_all_nonzero()
                    print("missing chunks now:", miss, flush=True)
                    if not miss:
                        os.replace(PART, OUT)
                        print("finalized", OUT, os.path.getsize(OUT), flush=True)
                        return 0
                else:
                    print("bad chunk from", u[:50], len(b), flush=True)
            except Exception as e:  # noqa: BLE001
                print("err", u[:45], repr(e)[:100], flush=True)
        time.sleep(10)
    print("gave up", flush=True)
    return 1


if __name__ == "__main__":
    sys.exit(main())
