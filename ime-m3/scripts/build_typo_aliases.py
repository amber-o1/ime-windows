#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate a typo-alias phrase list from rime-ice dictionaries.

For high-frequency words, generate single-edit typo spellings (one deletion or
one adjacent transposition) that are NOT the code of any reasonably frequent
word, so that typing the typo still yields the intended word as top candidate
via custom_phrase (exact code match, weight 99) without stealing normal inputs.

Usage: build_typo_aliases.py [--min-weight N] [--protect-weight N] [--max-chars N]
Outputs: ime-m3/data/typo_aliases.tsv (word<TAB>variant)
"""
import argparse
import collections
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
M3 = os.path.dirname(HERE)
WS = os.path.dirname(M3)
DICT_DIR = os.path.join(WS, "ime-m0", "upstream", "rime-ice", "cn_dicts")
FILES = ["8105.dict.yaml", "base.dict.yaml", "ext.dict.yaml", "tencent.dict.yaml", "others.dict.yaml"]
CJK = re.compile(r"^[\u4e00-\u9fff]+$")


def load_dicts():
    words = {}          # word -> (code_letters, weight)
    code_weight = collections.defaultdict(int)  # concatenated code -> max weight
    for fn in FILES:
        path = os.path.join(DICT_DIR, fn)
        in_body = False
        for line in open(path, encoding="utf-8"):
            line = line.rstrip("\n")
            if not in_body:
                if line.strip() == "...":
                    in_body = True
                continue
            if not line or line.startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) < 2:
                continue
            word, code = parts[0], parts[1]
            try:
                weight = int(parts[2]) if len(parts) > 2 and parts[2].strip() else 0
            except ValueError:
                continue
            letters = code.replace(" ", "")
            if not letters.isalpha() or not letters.islower():
                continue
            if word not in words or weight > words[word][1]:
                words[word] = (letters, weight)
            if weight > code_weight[letters]:
                code_weight[letters] = weight
    return words, code_weight


def variants(code):
    out = set()
    n = len(code)
    if n < 4:
        return out
    # single deletion
    for i in range(n):
        out.add(code[:i] + code[i + 1:])
    # adjacent transposition
    for i in range(n - 1):
        if code[i] != code[i + 1]:
            out.add(code[:i] + code[i + 1] + code[i] + code[i + 2:])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-weight", type=int, default=4000, help="min weight of source words")
    ap.add_argument("--protect-weight", type=int, default=5000, help="variant is rejected if it is the code of any word with weight >= this")
    ap.add_argument("--max-chars", type=int, default=4, help="max characters in source word")
    ap.add_argument("--max-syllables", type=int, default=4)
    ap.add_argument("--limit", type=int, default=0, help="cap source words (0 = no cap)")
    args = ap.parse_args()

    words, code_weight = load_dicts()
    print("loaded words=%d codes=%d" % (len(words), len(code_weight)))

    # source words: CJK only, 2..max_chars chars, 2..max_syllables syllables (code/2 heuristic?), high weight
    sources = []
    for w, (code, weight) in words.items():
        if weight < args.min_weight:
            continue
        if not CJK.match(w) or len(w) < 2 or len(w) > args.max_chars:
            continue
        if code == w:  # skip non-pinyin
            continue
        nsyl = len(code) / 2.5  # rough not used; rely on dict code in code_weight
        sources.append((weight, w, code))
    sources.sort(reverse=True)
    if args.limit:
        sources = sources[:args.limit]
    print("source words=%d" % len(sources))

    best = {}  # variant -> (weight, word, code)
    skipped_protected = 0
    for weight, w, code in sources:
        for v in variants(code):
            if len(v) < 4:
                continue
            if code_weight.get(v, 0) >= args.protect_weight:
                skipped_protected += 1
                continue
            cur = best.get(v)
            if cur is None or weight > cur[0]:
                best[v] = (weight, w, code)
    print("variants kept=%d (skipped_protected=%d)" % (len(best), skipped_protected))

    out_path = os.path.join(M3, "data", "typo_aliases.tsv")
    lines = []
    for v, (weight, w, code) in sorted(best.items()):
        lines.append("%s\t%s\t# %s <- %s (%d)" % (w, v, v, code, weight))
    # note: custom_phrase format is word<TAB>code; trailing comment is not allowed -> strip
    lines = ["%s\t%s" % (w, v) for v, (weight, w, code) in sorted(best.items())]
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    size = os.path.getsize(out_path)
    print("wrote %s lines=%d bytes=%d" % (out_path, len(lines), size))

    # check target eval typo cases
    targets = ["zhonggou", "guangzou", "shenzhn", "mingtianjia", "znogguo"]
    for t in targets:
        hit = best.get(t)
        print("target %-14s -> %s" % (t, ("%s (from %s, %d)" % (hit[1], hit[2], hit[0])) if hit else "MISS"))


if __name__ == "__main__":
    main()
