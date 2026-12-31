# -*- coding: utf-8 -*-
"""Dump Rime candidates for all non-association cases in eval-v2.csv.

Runs tools/rime_dump.exe against the local rime-user dir (deployed rime-ice).
Output: data/eval-v2-candidates.jsonl (one JSON per case with 10 candidates, 2 pages).
Association cases are kept in eval-v2.csv only (they need live UI context).
"""
import csv, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVAL = os.path.join(ROOT, 'data', 'eval-v2.csv')
TSV = os.path.join(ROOT, 'data', 'eval-v2-inputs.tsv')
OUT = os.path.join(ROOT, 'data', 'eval-v2-candidates.jsonl')
TOOL = os.path.join(ROOT, 'tools', 'rime_dump.exe')
RIME_DIR = os.path.join(ROOT, 'rime-user')


def main():
    rows = list(csv.DictReader(open(EVAL, encoding='utf-8-sig', newline='')))
    n = 0
    with open(TSV, 'w', encoding='utf-8', newline='') as f:
        for r in rows:
            if r['assertion'] == 'shown_not_committed':
                continue
            if not r['pinyin_input']:
                continue
            assert r['pinyin_input'].isascii(), r
            f.write(f"{r['id']}\t{r['pinyin_input']}\n")
            n += 1
    print('cases to dump:', n)
    cmd = [TOOL, RIME_DIR, TSV, OUT, '--pages', '2']
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace')
    print(p.stdout[-1200:])
    if p.returncode != 0:
        sys.exit(p.returncode)
    lines = sum(1 for _ in open(OUT, encoding='utf-8'))
    print('dumped', lines, 'lines')


if __name__ == '__main__':
    main()
