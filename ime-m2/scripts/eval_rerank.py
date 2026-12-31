# -*- coding: utf-8 -*-
"""Evaluate reranking systems on eval-v2; hyper-parameters tuned on dev only.

Systems:
  rime          : Rime order as-is
  emoji_filter  : drop emoji/symbol candidates, keep Rime order
  lm_4m / lm_31m: emoji_filter + LM rerank with coverage guard + Rime rank prior

Ranking rule (coverage-guarded):
  1. drop emoji/symbol candidates (rule filter)
  2. only candidates whose character length >= syllable count (from Rime preedit) when
     syllable count >= 2 are eligible for reordering; shorter candidates keep original
     relative order and are appended after the eligible ones (prevents single-char
     candidates from hijacking the top slot)
  3. score = logp_total / n_tokens^alpha + lam * (-log2(orig_rank + 1))
     alpha in {0.5, 1.0}, lam in {0, 0.5, 1, 1.5, 2, 3, 4}; grid tuned on dev by pass count

Outputs: reports/rerank-eval.json, reports/rerank-eval.md
"""
import argparse, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from eval_lib import load_eval, load_pools, filter_candidates, score_case, summarize
from lm_score import LMScorer

ALPHAS = (0.5, 1.0)
LAMS = (0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0)


def nsyl_of(pool):
    pre = (pool or {}).get('preedit', '') or ''
    parts = pre.split()
    return len(parts) if parts else None


def rerank(fc, scored, alpha, lam, nsyl):
    if not fc:
        return []
    if nsyl is not None and nsyl >= 2:
        elig = [i for i, c in enumerate(fc) if len(c['text']) >= nsyl]
    else:
        elig = []
    if not elig:
        elig = list(range(len(fc)))
    elig_set = set(elig)
    rows = []
    for i in elig:
        lp, n = scored[i]
        s = lp / (max(1, n) ** alpha) + lam * (-math.log2(i + 2))
        rows.append((-s, i, fc[i]['text']))
    rows.sort()
    out = [t for _, _, t in rows]
    out += [c['text'] for i, c in enumerate(fc) if i not in elig_set]
    return out


def eval_with(rows, pools, cache, alpha, lam, use_lm):
    recs = []
    for r in rows:
        if r['assertion'] == 'shown_not_committed':
            continue
        pool = pools.get(r['id'])
        if use_lm:
            fc, sc = cache[r['id']]
            texts = rerank(fc, sc, alpha, lam, nsyl_of(pool))
        else:
            texts = [c['text'] for c in filter_candidates(pool['candidates'])]
        recs.append(score_case(r, pool, texts))
    return recs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ckpts', nargs='*', default=[])
    ap.add_argument('--out', default=os.path.join('reports', 'rerank-eval.json'))
    ap.add_argument('--md', default=os.path.join('reports', 'rerank-eval.md'))
    args = ap.parse_args()
    ckpts = args.ckpts or [p for p in [os.path.join('models', 'lm_4m.pt'), os.path.join('models', 'lm_31m.pt')]
                           if os.path.exists(p)]
    rows = load_eval()
    pools = load_pools()

    base_recs = eval_with(rows, pools, None, 1.0, 0.0, False)
    # rime raw order
    rime_recs = [score_case(r, pools.get(r['id']), [c['text'] for c in pools[r['id']]['candidates']])
                 for r in rows if r['assertion'] != 'shown_not_committed']
    filt_recs = [r for r in base_recs]
    result = {'systems': {
        'rime': {'records': rime_recs, 'summary': summarize(rime_recs)},
        'emoji_filter': {'records': filt_recs, 'summary': summarize(filt_recs)},
    }, 'hparams': {}}

    for ck in ckpts:
        name = os.path.splitext(os.path.basename(ck))[0]
        print('loading', ck, flush=True)
        scorer = LMScorer(ck)
        cache = {}
        for r in rows:
            if r['assertion'] == 'shown_not_committed':
                continue
            pool = pools.get(r['id'])
            fc = filter_candidates(pool['candidates'])
            cache[r['id']] = (fc, scorer.score_texts([c['text'] for c in fc]) if fc else [])

        best = None
        for alpha in ALPHAS:
            for lam in LAMS:
                recs = eval_with(rows, pools, cache, alpha, lam, True)
                dev = [x for x in recs if x['split'] == 'dev']
                p = sum(1 for x in dev if x['pass'])
                # tie-break: larger lam (closer to Rime), then smaller alpha, then smaller lam
                key = (p, lam, -alpha)
                if best is None or key > best[0]:
                    best = (key, alpha, lam, p)
        _, alpha, lam, dev_pass = best
        n_dev = len([r for r in filt_recs if r['split'] == 'dev'])
        recs = eval_with(rows, pools, cache, alpha, lam, True)
        result['systems'][name] = {'records': recs, 'summary': summarize(recs),
                                   'hparams': {'alpha': alpha, 'lam': lam, 'dev_pass': dev_pass, 'n_dev': n_dev}}
        result['hparams'][name] = {'alpha': alpha, 'lam': lam}
        print(f'{name}: dev={dev_pass}/{n_dev} alpha={alpha} lam={lam}', flush=True)

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    json.dump(result, open(args.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    sysnames = list(result['systems'].keys())
    lines = ['# M2 rerank evaluation (eval-v2, 10-candidate pool)', '']
    lines += ['## Split summary (ALL scored categories)', '',
              '| split | ' + ' | '.join(sysnames) + ' |', '|---|' + '---|' * len(sysnames)]
    for split in ('baseline', 'dev', 'test'):
        cells = []
        for sname in sysnames:
            sd = result['systems'][sname]
            s = summarize([r for r in sd['records'] if r['split'] == split])['ALL']
            cells.append(f"{s['pass']}/{s['n']} ({s['pass_rate']:.3f})")
        lines.append(f'| {split} | ' + ' | '.join(cells) + ' |')
    lines += ['', 'Recall@10 (candidate pool ceiling; independent of rerank):', '']
    cells = []
    for sname in sysnames:
        sd = result['systems'][sname]
        s = summarize([r for r in sd['records'] if r['split'] in ('dev', 'test')])['ALL']
        cells.append(f"{s['recall10']}/{s['n']} ({s['recall10_rate']:.3f})")
    lines.append('- dev+test: ' + ' | '.join(f'{c}' for c in cells))
    lines += ['', '## By category (dev+test)', '',
              '| category | n | ' + ' | '.join(sysnames) + ' |', '|---|---|' + '---|' * len(sysnames)]
    cats = sorted({r['category'] for r in filt_recs})
    for c in cats:
        cells = []
        for sname in sysnames:
            rs = [r for r in result['systems'][sname]['records'] if r['category'] == c and r['split'] in ('dev', 'test')]
            cells.append(f"{sum(1 for x in rs if x['pass'])}/{len(rs)}")
        n = len([r for r in filt_recs if r['category'] == c and r['split'] in ('dev', 'test')])
        lines.append(f'| {c} | {n} | ' + ' | '.join(cells) + ' |')
    lines += ['', '## Hyper-parameters (selected on dev only)', '']
    for name, hp in result['hparams'].items():
        lines.append(f'- `{name}`: alpha={hp["alpha"]}, lambda={hp["lam"]}')
    # fixed / regressed vs emoji_filter
    fp = {r['id']: r['pass'] for r in filt_recs}
    info = {r['id']: r for r in rows}
    lines += ['', '## Changes vs emoji_filter baseline', '']
    for sname in sysnames:
        if sname in ('rime', 'emoji_filter'):
            continue
        recs = result['systems'][sname]['records']
        fix = [r for r in recs if not fp.get(r['id']) and r['pass']]
        reg = [r for r in recs if fp.get(r['id']) and not r['pass']]
        lines.append(f'### {sname}: fixed={len(fix)} regressed={len(reg)}')
        for r in fix:
            lines.append(f"- FIXED `{r['id']}` [{r['category']}] `{r['input']}` -> `{r['expected']}` (rank now {r['rank']})")
        for r in reg:
            lines.append(f"- REGRESSED `{r['id']}` [{r['category']}] `{r['input']}` -> `{r['expected']}` (top1 now `{r['top1']}`)")
        lines.append('')
    open(args.md, 'w', encoding='utf-8').write('\n'.join(lines))
    print('wrote', args.out, args.md)
    for sname in sysnames:
        recs = result['systems'][sname]['records']
        parts = []
        for sp in ('baseline', 'dev', 'test'):
            s = summarize([r for r in recs if r['split'] == sp])['ALL']
            parts.append(f"{sp}={s['pass']}/{s['n']}")
        print(f'{sname:14s} ' + ' '.join(parts))


if __name__ == '__main__':
    main()
