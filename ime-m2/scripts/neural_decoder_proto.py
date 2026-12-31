# -*- coding: utf-8 -*-
"""M2 exploratory prototype: offline beam-search decoder over rime-ice lexicon,
rescored with the 4M char LM (+ dictionary word weight prior).

Motivation: on eval-v2, most long-sentence failures are *generation gaps* (Rime emits a
single sentence hypothesis that already contains the wrong homophone, so a pure reranker
cannot fix them). This prototype checks whether the 4M LM can pick a better sentence when
we generate K hypotheses from the lexicon lattice offline.

Input : Rime preedit syllables (from eval-v2-candidates.jsonl) for long-sentence cases.
Output: reports/neural-decoder-proto.json / .md
Note  : offline feasibility only - NOT integrated into Weasel; latency not representative.
"""
import argparse, csv, json, math, os, pickle, sys, time
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from eval_lib import load_eval, load_pools

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WS = os.path.dirname(ROOT)
DICT_DIR = os.path.join(WS, 'ime-m0', 'upstream', 'rime-ice', 'cn_dicts')
LEX_CACHE = os.path.join(ROOT, 'data', 'lattice_lexicon.pkl')
CJK = lambda ch: '\u4e00' <= ch <= '\u9fff'


def norm_syl(s):
    return s.strip().lower().replace('u:', 'v').replace('ü', 'v')


def build_lexicon():
    if os.path.exists(LEX_CACHE):
        return pickle.load(open(LEX_CACHE, 'rb'))
    best = {}
    files = ['base.dict.yaml', 'ext.dict.yaml', '8105.dict.yaml', 'others.dict.yaml', '41448.dict.yaml']
    for fn in files:
        for line in open(os.path.join(DICT_DIR, fn), encoding='utf-8'):
            line = line.rstrip('\n')
            if not line or line[0] in '#-.':
                continue
            parts = line.split('\t')
            if len(parts) < 2:
                continue
            word, py = parts[0].strip(), parts[1].strip()
            if not word or not all(CJK(c) for c in word) or len(word) > 8:
                continue
            syls = tuple(norm_syl(x) for x in py.split())
            if len(syls) != len(word):
                continue
            w = 100
            if len(parts) >= 3:
                try:
                    w = int(parts[2])
                except ValueError:
                    w = 100
            key = syls
            prev = best.get((key, word))
            if prev is None or w > prev:
                best[(key, word)] = w
    lex = defaultdict(list)
    for (key, word), w in best.items():
        lex[key].append((word, w))
    for k in lex:
        lex[k].sort(key=lambda x: -x[1])
        lex[k] = lex[k][:16]
    lex = dict(lex)
    pickle.dump(lex, open(LEX_CACHE, 'wb'))
    return lex


def decode(sylls, lex, scorer, alpha, beam=6, max_word_syl=6, dict_scale=1.0):
    """Viterbi-style beam over syllable lattice. Returns best text + logprob details."""
    L = len(sylls)
    # beams[pos] = list of (combined, lm_lp, dict_lp, text)
    beams = [[] for _ in range(L + 1)]
    beams[0] = [(0.0, 0.0, 0.0, '')]
    for pos in range(L):
        if not beams[pos]:
            continue
        exp = []  # (lm_lp, dict_lp, text)
        seen = set()
        for _, lm0, d0, text in beams[pos]:
            for l in range(1, max_word_syl + 1):
                if pos + l > L:
                    break
                key = tuple(sylls[pos:pos + l])
                opts = lex.get(key)
                if not opts:
                    continue
                for word, w in opts[:10]:
                    nt = text + word
                    if nt in seen:
                        continue
                    seen.add(nt)
                    exp.append((nt, d0 + math.log1p(w)))
        if not exp:
            continue
        scores = scorer.score_texts([t for t, _ in exp])
        nxt = []
        for (nt, dlp), (lp, ntok) in zip(exp, scores):
            comb = lp + alpha * dlp
            nxt.append((comb, lp, dlp, nt))
        # merge with any existing beams[pos+len] later; here we add to fixed length buckets
        # We need to know word length used -> recompute by storing pos when created.
        # Simpler: instead of per-pos buckets indexed by end, use dictionary below.
    return None


def decode_beam(sylls, lex, scorer, alpha, beam=5, max_word_syl=6):
    """Beam search over positions with fixed-length buckets; returns top final hypotheses."""
    L = len(sylls)
    # frontier: dict pos -> list of (comb, lm_lp, dict_lp, text)
    buckets = defaultdict(list)
    buckets[0] = [(0.0, 0.0, 0.0, '')]
    for pos in range(L):
        states = buckets.get(pos)
        if not states:
            continue
        states = sorted(states, key=lambda x: -x[0])[:beam]
        exp = []
        seen = set()
        for comb0, lm0, d0, text in states:
            for l in range(1, max_word_syl + 1):
                if pos + l > L:
                    break
                key = tuple(sylls[pos:pos + l])
                opts = lex.get(key)
                if not opts:
                    continue
                for word, w in opts[:10]:
                    nt = text + word
                    if nt in seen:
                        continue
                    seen.add(nt)
                    exp.append((pos + l, nt, d0 + math.log1p(w)))
        if not exp:
            continue
        scores = scorer.score_texts([t for _, t, _ in exp])
        for (end, nt, dlp), (lp, ntok) in zip(exp, scores):
            comb = lp + alpha * dlp
            buckets[end].append((comb, lp, dlp, nt))
        # prune bucket end target later
    finals = buckets.get(L, [])
    finals.sort(key=lambda x: -x[0])
    out, seen = [], set()
    for comb, lp, dlp, text in finals:
        if text in seen:
            continue
        seen.add(text)
        out.append({'text': text, 'score': round(comb, 3), 'lm_lp': round(lp, 3), 'dict_lp': round(dlp, 3)})
        if len(out) >= 10:
            break
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ckpt', default=os.path.join(ROOT, 'models', 'lm_4m.pt'))
    ap.add_argument('--alphas', nargs='*', type=float, default=[0.0, 0.1, 0.2, 0.3, 0.5])
    ap.add_argument('--out', default=os.path.join(ROOT, 'reports', 'neural-decoder-proto.json'))
    ap.add_argument('--md', default=os.path.join(ROOT, 'reports', 'neural-decoder-proto.md'))
    ap.add_argument('--beam', type=int, default=5)
    args = ap.parse_args()
    from lm_score import LMScorer
    t0 = time.time()
    lex = build_lexicon()
    print(f'lexicon keys={len(lex)} built/loaded in {time.time()-t0:.1f}s', flush=True)
    scorer = LMScorer(args.ckpt)
    rows = [r for r in load_eval() if r['category'] in ('long_sentence_ctx', 'long_sentence')]
    pools = load_pools()
    cases = []
    for r in rows:
        p = pools.get(r['id'])
        if not p:
            continue
        syls = []
        ok = True
        for s in p['preedit'].split():
            if not s.isalpha():
                ok = False
                break
            syls.append(norm_syl(s))
        if not ok or not syls:
            print('skip (non-alpha preedit)', r['id'], p['preedit'])
            continue
        cases.append((r, p, syls))
    print('long cases:', len(cases), 'alphas:', args.alphas, flush=True)

    # run decoding once per alpha? LM scoring dominates; cache per (sylls) independent of alpha for beam prune though
    results = {}
    for alpha in args.alphas:
        t1 = time.time()
        recs = []
        for r, p, syls in cases:
            hyps = decode_beam(syls, lex, scorer, alpha, beam=args.beam)
            top1 = hyps[0]['text'] if hyps else ''
            exp = r['expected']
            recs.append({
                'id': r['id'], 'split': r['split'], 'category': r['category'],
                'expected': exp, 'rime_top1': p['commit_preview'] or (p['candidates'][0]['text'] if p['candidates'] else ''),
                'decoder_top1': top1,
                'rime_pass': (p['commit_preview'] or (p['candidates'][0]['text'] if p['candidates'] else '')) == exp,
                'decoder_pass': top1 == exp,
                'in_nbest': any(h['text'] == exp for h in hyps),
                'n_hyps': len(hyps),
                'hyps': [h['text'] for h in hyps[:5]],
            })
        results[str(alpha)] = recs
        dev = [x for x in recs if x['split'] == 'dev']
        print(f"alpha={alpha}: dev pass={sum(1 for x in dev if x['decoder_pass'])}/{len(dev)} "
              f"all pass={sum(1 for x in recs if x['decoder_pass'])}/{len(recs)} "
              f"nbest_cover={sum(1 for x in recs if x['in_nbest'])}/{len(recs)} ({time.time()-t1:.1f}s)", flush=True)

    # choose alpha on dev (tie-break closer to 0 = pure LM), then report dev/test
    def key(item):
        alpha_s, recs = item
        dev = [x for x in recs if x['split'] == 'dev']
        return (sum(1 for x in dev if x['decoder_pass']), -abs(float(alpha_s)))
    best_alpha, best_recs = max(results.items(), key=key)
    rime_pass = sum(1 for x in best_recs if x['rime_pass'])
    dec_pass = sum(1 for x in best_recs if x['decoder_pass'])
    nbest = sum(1 for x in best_recs if x['in_nbest'])
    summary = {
        'cases': len(best_recs),
        'rime_top1_pass': rime_pass,
        'decoder_top1_pass': dec_pass,
        'nbest_contains_expected': nbest,
        'best_alpha': float(best_alpha),
        'by_alpha': {a: {'pass': sum(1 for x in recs if x['decoder_pass']),
                         'rim_pass': sum(1 for x in recs if x['rime_pass']),
                         'nbest': sum(1 for x in recs if x['in_nbest'])} for a, recs in results.items()},
    }
    json.dump({'summary': summary, 'records': best_recs, 'all_alphas': {a: [x['decoder_pass'] for x in recs] for a, recs in results.items()}},
              open(args.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    fixed = [x for x in best_recs if x['decoder_pass'] and not x['rime_pass']]
    reg = [x for x in best_recs if x['rime_pass'] and not x['decoder_pass']]
    lines = ['# M2 prototype: offline lattice beam decoder + 4M LM rescoring', '',
             f'- cases: {len(best_recs)} (long sentences, Rime preedit syllables as input)',
             f'- Rime top1: {rime_pass}/{len(best_recs)} = {rime_pass/len(best_recs):.3f}',
             f'- Decoder top1 (alpha={best_alpha}, beam={args.beam}): {dec_pass}/{len(best_recs)} = {dec_pass/len(best_recs):.3f}',
             f'- n-best contains expected: {nbest}/{len(best_recs)} = {nbest/len(best_recs):.3f}',
             f'- fixed: {len(fixed)}, regressed: {len(reg)}', '',
             '## By alpha (dev-selected)', '',
             '| alpha | decoder pass | rime pass | nbest cover |', '|---|---|---|---|']
    for a, info in summary['by_alpha'].items():
        lines.append(f"| {a} | {info['pass']} | {info['rim_pass']} | {info['nbest']} |")
    lines += ['', '## Fixed cases', '']
    for x in fixed:
        lines.append(f"- `{x['id']}`: rime=`{x['rime_top1']}` -> decoder=`{x['decoder_top1']}` (expected=`{x['expected']}`)")
    lines += ['', '## Regressed cases', '']
    for x in reg:
        lines.append(f"- `{x['id']}`: rime=`{x['rime_top1']}` -> decoder=`{x['decoder_top1']}` (expected=`{x['expected']}`)")
    lines += ['', '## Remaining misses (dev+test)', '']
    for x in best_recs:
        if not x['decoder_pass']:
            lines.append(f"- `{x['id']}` expected=`{x['expected']}` decoder=`{x['decoder_top1']}` in_nbest={x['in_nbest']}")
    open(args.md, 'w', encoding='utf-8').write('\n'.join(lines))
    print('SUMMARY', json.dumps(summary, ensure_ascii=False))
    print('wrote', args.out, args.md)


if __name__ == '__main__':
    main()
