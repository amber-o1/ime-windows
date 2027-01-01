#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Resume a partially downloaded sparse .part file produced by dl_range.py.

For each 1 MiB chunk, check whether the region in the existing .part file is all zero
(i.e. never written); fetch only those chunks. Safe to rerun.

Usage: dl_resume.py URL OUT [--threads N]
"""
import argparse
import concurrent.futures
import os
import sys
import time
import urllib.request
from pathlib import Path

CHUNK = 1 << 20


def fetch_chunk(url, start, end, path, idx):
    pos = start
    for attempt in range(40):
        try:
            req = urllib.request.Request(url)
            req.add_header("Range", "bytes=%d-%d" % (pos, end))
            req.add_header("User-Agent", "curl/8.4.0")
            with urllib.request.urlopen(req, timeout=45) as r, open(path, "r+b") as f:
                f.seek(pos)
                while pos <= end:
                    buf = r.read(min(65536, end - pos + 1))
                    if not buf:
                        break
                    f.write(buf)
                    pos += len(buf)
            if pos > end:
                return idx, True
        except Exception as e:  # noqa: BLE001
            time.sleep(1.0 + min(attempt, 8) * 0.7)
    return idx, False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("out")
    ap.add_argument("--threads", type=int, default=12)
    ap.add_argument("--expect-size", type=int, default=0)
    args = ap.parse_args()

    part = args.out + ".part"
    if not os.path.exists(part):
        raise SystemExit("no .part file: " + part)
    total = os.path.getsize(part)
    if args.expect_size and total != args.expect_size:
        raise SystemExit("part size %d != expect %d" % (total, args.expect_size))

    # determine missing chunks
    missing = []
    with open(part, "rb") as f:
        for i, off in enumerate(range(0, total, CHUNK)):
            f.seek(off)
            n = min(CHUNK, total - off)
            buf = f.read(n)
            if buf.count(0) == len(buf):
                missing.append((off, off + n - 1, i))
    print("total=%d chunks=%d missing=%d" % (total, (total + CHUNK - 1) // CHUNK, len(missing)), flush=True)
    if not missing:
        os.replace(part, args.out)
        print("complete ->", args.out)
        return

    t0 = time.time()
    done = 0
    failed = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.threads) as ex:
        futs = [ex.submit(fetch_chunk, args.url, s, e, part, idx) for s, e, idx in missing]
        for fu in concurrent.futures.as_completed(futs):
            idx, ok = fu.result()
            if ok:
                done += 1
            else:
                failed.append(idx)
            if done % 5 == 0 or done == len(missing):
                el = time.time() - t0
                print("  chunks %d/%d (%.0f%%) %.0fs %.0f KB/s" % (done, len(missing), 100.0 * done / len(missing), el, done * CHUNK / 1024.0 / max(el, 0.1)), flush=True)
    if failed:
        print("FAILED chunks:", failed[:20], "count", len(failed))
        sys.exit(2)
    # final zero check + move
    still = []
    with open(part, "rb") as f:
        for i, off in enumerate(range(0, total, CHUNK)):
            f.seek(off)
            n = min(CHUNK, total - off)
            if f.read(n).count(0) == n:
                still.append(i)
    if still:
        print("zero chunks remain:", still[:20])
        sys.exit(3)
    os.replace(part, args.out)
    print("saved", args.out, total, "elapsed %.0fs" % (time.time() - t0))


if __name__ == "__main__":
    main()
