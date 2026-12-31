# -*- coding: utf-8 -*-
"""Shared helpers: load eval-v2, candidate pools, emoji rule filter, scoring."""
import csv, json, os, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVAL = os.path.join(ROOT, 'data', 'eval-v2.csv')
POOL = os.path.join(ROOT, 'data', 'eval-v2-candidates.jsonl')


def is_symbol_char(ch: str) -> bool:
    cp = ord(ch)
    if cp in (0x200D, 0xFE0F, 0xFE0E, 0x20E3):
        return True
    if 0x1F000 <= cp <= 0x1FAFF:  # emoji, regional indicators, skin tones, etc.
        return True
    if 0x2190 <= cp <= 0x2BFF:    # arrows, misc technical, dingbats, symbols
        return True
    if 0x2600 <= cp <= 0x27BF:
        return True
    if 0xE0020 <= cp <= 0xE007F:  # tag chars
        return True
    return unicodedata.category(ch).startswith('S')


def has_symbol(text: str) -> bool:
    return any(is_symbol_char(c) for c in text)


def load_eval():
    rows = list(csv.DictReader(open(EVAL, encoding='utf-8-sig', newline='')))
    return rows


def load_pools():
    pools = {}
    for line in open(POOL, encoding='utf-8'):
        line = line.strip()
        if not line:
            continue
        d = json.loads(line)
        pools[d['id']] = d
    return pools


def filter_candidates(cands, drop_symbols=True):
    if not drop_symbols:
        return list(cands)
    return [c for c in cands if not has_symbol(c['text'])]


def rank_of(expected: str, texts):
    for i, t in enumerate(texts):
        if t == expected:
            return i + 1
    return None


def score_case(row, pool, ranked_texts=None):
    """Return dict of per-case metrics given a candidate ranking (default: rime order).

    ranked_texts: list of candidate strings already in the ranking to evaluate.
    For punctuation cases the expected output comes from commit_text.
    """
    assertion = row['assertion']
    expected = row['expected']
    if assertion == 'shown_not_committed':
        return None
    pool = pool or {'candidates': [], 'commit_text': '', 'commit_preview': ''}
    base_texts = [c['text'] for c in pool['candidates']]
    if ranked_texts is None:
        ranked_texts = base_texts
    commit = pool.get('commit_text') or ''
    preview = pool.get('commit_preview') or ''
    rec = {
        'id': row['id'], 'category': row['category'], 'split': row['split'],
        'assertion': assertion, 'expected': expected, 'input': row['pinyin_input'],
        'pool_size': len(base_texts),
        'top1': ranked_texts[0] if ranked_texts else (commit or preview),
        'commit_text': commit,
    }
    rec['base_rank'] = rank_of(expected, base_texts)
    rec['rank'] = rank_of(expected, ranked_texts)
    if assertion == 'top1':
        rec['pass'] = (rec['top1'] == expected)
    elif assertion == 'punct' or (row['category'] == 'punctuation'):
        rec['pass'] = (commit == expected)
        rec['rank'] = 1 if rec['pass'] else None
    else:  # top5 / suggestion_only / shown_not_committed
        rec['pass'] = expected in ranked_texts[:5]
    rec['recall10'] = expected in base_texts[:10]
    return rec


def summarize(records):
    out = {}
    for r in records:
        cat = r['category']
        for key in ('ALL', cat):
            s = out.setdefault(key, {'n': 0, 'pass': 0, 'recall10': 0, 'rank_found': 0})
            s['n'] += 1
            s['pass'] += int(bool(r['pass']))
            s['recall10'] += int(bool(r['recall10']))
            s['rank_found'] += int(r['rank'] is not None)
    for k, s in out.items():
        s['pass_rate'] = round(s['pass'] / s['n'], 4) if s['n'] else 0
        s['recall10_rate'] = round(s['recall10'] / s['n'], 4) if s['n'] else 0
        s['covers_rate'] = round((s['recall10'] + 0) / s['n'], 4) if s['n'] else 0
    return out
