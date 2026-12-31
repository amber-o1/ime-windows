# -*- coding: utf-8 -*-
"""Build the char-level LM training corpus from rime-ice dictionaries.

Outputs:
  data/lm_words.tsv   word<TAB>weight<TAB>source  (deduped, max weight per word)
  data/lm_vocab.json  {itos: [...], stoi: {...}, stats: {...}}
  data/lm_train.txt   word<TAB>weight  (filtered to vocab + length<=24 + no weird chars)

Data provenance: rime-ice dictionaries (cn_dicts/*.dict.yaml); see M1 license audit.
"""
import json, os, re, sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WS = os.path.dirname(ROOT)
DICT_DIR = os.path.join(WS, 'ime-m0', 'upstream', 'rime-ice', 'cn_dicts')
OUT_TSV = os.path.join(ROOT, 'data', 'lm_words.tsv')
OUT_VOCAB = os.path.join(ROOT, 'data', 'lm_vocab.json')
OUT_TRAIN = os.path.join(ROOT, 'data', 'lm_train.txt')

VOCAB_SIZE = 8000
MAX_LEN = 24
ALLOWED = re.compile(r'^[\u4e00-\u9fffA-Za-z0-9]+$')


def parse_dict(path):
    entries = []
    for line in open(path, encoding='utf-8'):
        line = line.rstrip('\n')
        if not line or line[0] in '#-.':
            continue
        parts = line.split('\t')
        if len(parts) < 2:
            continue
        word = parts[0].strip()
        if not word:
            continue
        # 3 cols: word, pinyin, weight ; 2 cols: word, pinyin (dark) or word, weight (tencent)
        weight = 100
        if len(parts) >= 3:
            try:
                weight = int(parts[2])
            except ValueError:
                weight = 100
        entries.append((word, weight))
    return entries


def main():
    dicts = [('base', 'base.dict.yaml'), ('ext', 'ext.dict.yaml'), ('tencent', 'tencent.dict.yaml'),
             ('8105', '8105.dict.yaml'), ('41448', '41448.dict.yaml'), ('others', 'others.dict.yaml')]
    best = {}
    src_of = {}
    for name, fn in dicts:
        p = os.path.join(DICT_DIR, fn)
        n = 0
        for word, weight in parse_dict(p):
            n += 1
            if word not in best or weight > best[word]:
                best[word] = weight
                src_of[word] = name
        print(f'{name:8s} parsed={n}')

    with open(OUT_TSV, 'w', encoding='utf-8', newline='') as f:
        for w, wgt in sorted(best.items(), key=lambda x: -x[1]):
            f.write(f'{w}\t{wgt}\t{src_of[w]}\n')
    print('unique words:', len(best))

    # char frequencies weighted by log(1+weight)
    counter = Counter()
    for w, wgt in best.items():
        if len(w) > MAX_LEN or not ALLOWED.match(w):
            continue
        inc = 1.0 + (wgt.bit_length() / 4.0)
        for ch in w:
            counter[ch] += inc
    specials = ['<pad>', '<bos>', '<eos>', '<unk>']
    chars = [c for c, _ in counter.most_common(VOCAB_SIZE)]
    itos = specials + chars
    stoi = {c: i for i, c in enumerate(itos)}
    json.dump({'itos': itos, 'stoi': stoi, 'stats': {'dict_words': len(best), 'kept_chars': len(chars),
                                                     'total_char_entries': sum(counter.values())}},
              open(OUT_VOCAB, 'w', encoding='utf-8'), ensure_ascii=False)
    print('vocab size:', len(itos), 'covered char types:', len(chars))

    kept = 0
    with open(OUT_TRAIN, 'w', encoding='utf-8', newline='') as f:
        for w, wgt in sorted(best.items(), key=lambda x: -x[1]):
            if len(w) > MAX_LEN or not ALLOWED.match(w):
                continue
            if any(ch not in stoi for ch in w):
                continue
            f.write(f'{w}\t{wgt}\n')
            kept += 1
    print('train entries kept:', kept, '->', OUT_TRAIN)


if __name__ == '__main__':
    main()
