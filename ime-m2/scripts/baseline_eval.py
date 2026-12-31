# -*- coding: utf-8 -*-
"""Evaluate Rime baseline candidates and the emoji-filter rule on eval-v2.

Usage: python baseline_eval.py [--out reports/baseline-eval-v2.json] [--md reports/baseline-eval-v2.md]
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from eval_lib import load_eval, load_pools, filter_candidates, score_case, summarize, has_symbol, ROOT


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=os.path.join(ROOT, 'reports', 'baseline-eval-v2.json'))
    ap.add_argument('--md', default=os.path.join(ROOT, 'reports', 'baseline-eval-v2.md'))
    args = ap.parse_args()

    rows = load_eval()
    pools = load_pools()
    base_recs, filt_recs = [], []
    emoji_cases = []
    for r in rows:
        if r['assertion'] == 'shown_not_committed':
            continue
        pool = pools.get(r['id'])
        texts = [c['text'] for c in pool['candidates']]
        base_recs.append(score_case(r, pool, texts))
        ftexts = [c['text'] for c in filter_candidates(pool['candidates'])]
        filt_recs.append(score_case(r, pool, ftexts))
        if any(has_symbol(t) for t in texts[:5]):
            emoji_cases.append(r['id'])

    # group summaries
    by_split = {}
    for split in ('baseline', 'dev', 'test'):
        rs = [x for x in base_recs if x['split'] == split]
        fs = [x for x in filt_recs if x['split'] == split]
        by_split[split] = {'n': len(rs), 'rime': summarize(rs), 'emoji_filter': summarize(fs)}

    report = {
        'cases_total': len(rows),
        'cases_scored': len(base_recs),
        'association_skipped': len(rows) - len(base_recs),
        'emoji_top5_cases': len(emoji_cases),
        'emoji_top5_case_ids': emoji_cases[:60],
        'by_split': by_split,
        'baseline_rime': summarize(base_recs),
        'emoji_filter': summarize(filt_recs),
        'records_rime': base_recs,
        'records_emoji_filter': filt_recs,
    }
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    json.dump(report, open(args.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    lines = ['# M2 baseline eval v2 (Rime rime-ice clean config, 10-candidate pool)', '',
             f'- cases total: {report["cases_total"]}, scored: {report["cases_scored"]} (association skipped: {report["association_skipped"]})',
             f'- cases with emoji/symbol in Rime top5: {report["emoji_top5_cases"]}', '',
             '## Summary by split and system', '',
             '| split | system | n | pass | pass_rate | recall@10 |', '|---|---|---|---|---|---|']
    for split, d in by_split.items():
        for sysname, key in (('rime', 'rime'), ('emoji_filter', 'emoji_filter')):
            s = d[key]['ALL']
            lines.append(f"| {split} | {sysname} | {s['n']} | {s['pass']} | {s['pass_rate']:.3f} | {s['recall10_rate']:.3f} |")
    lines += ['', '## By category (all splits)', '',
              '| category | n | rime pass | rime recall@10 | filter pass |', '|---|---|---|---|---|']
    cats = sorted(k for k in report['baseline_rime'] if k != 'ALL')
    for c in cats:
        a = report['baseline_rime'][c]
        b = report['emoji_filter'][c]
        lines.append(f"| {c} | {a['n']} | {a['pass']}/{a['n']} | {a['recall10']}/{a['n']} | {b['pass']}/{b['n']} |")
    lines += ['', '## Cases where candidate pool lacks expected (generation gap, recall@10 = 0)', '']
    gap = [r for r in base_recs if not r['recall10']]
    for r in gap[:80]:
        lines.append(f"- `{r['id']}` [{r['category']}] `{r['input']}` -> expected `{r['expected']}`, top1 `{r['top1']}`, pool={r['pool_size']}")
    lines += ['', f'Total recall@10 misses: {len(gap)} / {len(base_recs)}', '']
    open(args.md, 'w', encoding='utf-8').write('\n'.join(lines))
    print('wrote', args.out, args.md)
    for split, d in by_split.items():
        print(split, 'n=', d['rime']['ALL']['n'],
              'rime_pass=', d['rime']['ALL']['pass'], d['rime']['ALL']['pass_rate'],
              'filter_pass=', d['emoji_filter']['ALL']['pass'],
              'recall10=', d['rime']['ALL']['recall10_rate'])
    for c in cats:
        a = report['baseline_rime'][c]; b = report['emoji_filter'][c]
        print(f"  {c:18s} n={a['n']:3d} rime={a['pass']:3d} filter={b['pass']:3d} recall10={a['recall10']:3d}")


if __name__ == '__main__':
    main()
