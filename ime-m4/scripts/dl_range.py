#!/usr/bin/env python3
"""Concurrent HTTP range downloader (resumable) for slow links.

Usage: dl_range.py URL OUT [--threads N] [--expect-sha256 HEX] [--expect-size BYTES]
"""
import argparse
import concurrent.futures
import hashlib
import os
import sys
import time
import urllib.request

CHUNK = 1 << 20  # 1 MiB


def head_info(url):
    req = urllib.request.Request(url, method="GET")
    req.add_header("Range", "bytes=0-0")
    req.add_header("User-Agent", "curl/8.4.0")
    with urllib.request.urlopen(req, timeout=40) as r:
        cr = r.headers.get("Content-Range", "")
        code = r.status
    total = None
    accept_ranges = False
    if code == 206 and "/" in cr:
        total = int(cr.rsplit("/", 1)[1])
        accept_ranges = True
    elif r.headers.get("Content-Length"):
        total = int(r.headers["Content-Length"])
    return total, accept_ranges


def fetch_range(url, start, end, path, idx):
    """Download [start, end] into path at offset start, with retries."""
    pos = start
    for attempt in range(8):
        try:
            req = urllib.request.Request(url)
            req.add_header("Range", "bytes=%d-%d" % (pos, end))
            req.add_header("User-Agent", "curl/8.4.0")
            with urllib.request.urlopen(req, timeout=60) as r, open(path, "r+b") as f:
                f.seek(pos)
                while pos <= end:
                    buf = r.read(min(65536, end - pos + 1))
                    if not buf:
                        break
                    f.write(buf)
                    pos += len(buf)
            if pos > end:
                return idx, pos - start
        except Exception as e:  # noqa: BLE001
            sys.stderr.write("[t%d] retry %d at %d: %s\n" % (idx, attempt, pos, e))
            time.sleep(1.5 + attempt)
    raise SystemExit("thread %d failed at %d/%d" % (idx, pos, end + 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("out")
    ap.add_argument("--threads", type=int, default=8)
    ap.add_argument("--expect-sha256", default="")
    ap.add_argument("--expect-size", type=int, default=0)
    args = ap.parse_args()

    total = None
    last_err = None
    for attempt in range(10):
        try:
            total, ranges = head_info(args.url)
            last_err = None
            break
        except Exception as e:  # noqa: BLE001
            last_err = e
            sys.stderr.write("head retry %d: %s\n" % (attempt, e))
            time.sleep(4 + attempt * 3)
    if last_err is not None:
        raise SystemExit("head failed: %s" % last_err)
    if args.expect_size and total and total != args.expect_size:
        raise SystemExit("size mismatch: server=%d expect=%d" % (total, args.expect_size))
    if total is None:
        total = args.expect_size
    print("total=%s ranges=%s" % (total, ranges), flush=True)
    if not ranges or total <= 0:
        raise SystemExit("server does not support ranges; fall back to curl")

    part = args.out + ".part"
    # allocate sparse file
    with open(part, "wb") as f:
        f.truncate(total)
    # chunk list
    chunks = []
    off = 0
    i = 0
    while off < total:
        end = min(off + CHUNK - 1, total - 1)
        chunks.append((off, end, i))
        off = end + 1
        i += 1
    t0 = time.time()
    done = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.threads) as ex:
        futs = [ex.submit(fetch_range, args.url, s, e, part, idx) for s, e, idx in chunks]
        for fu in concurrent.futures.as_completed(futs):
            _, n = fu.result()
            done += n
            if done % (4 << 20) < CHUNK or done == total:
                el = time.time() - t0
                print("  %d/%d (%.0f%%) %.1f KB/s" % (done, total, 100.0 * done / total, done / 1024.0 / max(el, 0.1)), flush=True)
    # verify
    h = hashlib.sha256()
    with open(part, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    dig = h.hexdigest()
    print("sha256=%s elapsed=%.1fs" % (dig, time.time() - t0))
    if args.expect_sha256 and dig != args.expect_sha256:
        raise SystemExit("SHA256 mismatch: got %s expect %s" % (dig, args.expect_sha256))
    os.replace(part, args.out)
    print("saved", args.out, os.path.getsize(args.out))


if __name__ == "__main__":
    main()
