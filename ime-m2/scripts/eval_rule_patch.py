# -*- coding: utf-8 -*-
"""Evaluate the M2 rule/generation fix patch (fix/rime_ice.custom.yaml) offline.

Requires exp/rime-patch (copy of rime-user with fix/rime_ice.custom.yaml applied); the
script re-copies the patch file before running rime_dump with --no-emoji (the patch sets
the emoji switch default off; --no-emoji mirrors the schema default for the dumper).

Outputs: reports/rule-fixes-eval.{json,md}
"""
import csv, json, os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from eval_lib import load_eval, load_pools, score_case, summarize, has_symbol, ROOT

EVAL = os.path.join(ROOT, 'data', 'eval-v2.csv')
TSV = os.path.join(ROOT, 'exp', 'all-cases.tsv')
EXP_DIR = os.path.join(ROOT, 'exp', 'rime-final')
PATCH_SRC = os.path.join(ROOT, 'fix', 'rime_ice.custom.yaml')
PHRASE_SRC = os.path.join(ROOT, 'fix', 'custom_phrase_m2.txt')
OUT_JSONL = os.path.join(ROOT, 'exp', 'all-rule-fix-final.jsonl')


def main():
    shutil.copy2(PATCH_SRC, os.path.join(EXP_DIR, 'rime_ice.custom.yaml'))
    # idempotent custom_phrase append (exact-code typo aliases)
    cp_path = os.path.join(EXP_DIR, 'custom_phrase.txt')
    cp = open(cp_path, encoding='utf-8').read()
    add = open(PHRASE_SRC, encoding='utf-8').read()
    block = add.strip('\r\n')
    if block not in cp:
        if not cp.endswith('\n'):
            cp += '\n'
        open(cp_path, 'w', encoding='utf-8').write(cp + add)
    rows = load_eval()
    if not os.path.exists(TSV):
        with open(TSV, 'w', encoding='utf-8') as f:
            for r in rows:
                if r['assertion'] != 'shown_not_committed' and r['pinyin_input']:
                    f.write(f"{r['id']}\t{r['pinyin_input']}\n")
    tool = os.path.join(ROOT, 'tools', 'rime_dump.exe')
    p = subprocess.run([tool, EXP_DIR, TSV, OUT_JSONL, '--pages', '2', '--no-emoji'],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace')
    if p.returncode != 0:
        print(p.stdout[-800:]); sys.exit(p.returncode)
    patched = {}
    for line in open(OUT_JSONL, encoding='utf-8'):
        d = json.loads(line); patched[d['id']] = d
    base = load_pools()

    def score(pools):
        recs = {}
        for r in rows:
            if r['assertion'] == 'shown_not_committed':
                continue
            pool = pools[r['id']]
            recs[r['id']] = score_case(r, pool, [c['text'] for c in pool['candidates']])
        return recs

    rb, rp = score(base), score(patched)

    def split_summary(recs, split):
        return summarize([v for k, v in recs.items() if v['split'] == split])['ALL']

    fixed = sorted([k for k in rp if rp[k]['pass'] and not rb[k]['pass']])
    regressed = sorted([k for k in rp if rb[k]['pass'] and not rp[k]['pass']])
    symbol_before = sum(1 for pool in base.values() for c in pool['candidates'][:5] if has_symbol(c['text']))
    symbol_after = sum(1 for pool in patched.values() for c in pool['candidates'][:5] if has_symbol(c['text']))
    out = {
        'cases_scored': len(rb),
        'baseline': {sp: split_summary(rb, sp) for sp in ('baseline', 'dev', 'test')},
        'patched': {sp: split_summary(rp, sp) for sp in ('baseline', 'dev', 'test')},
        'fixed': fixed, 'regressed': regressed,
        'symbol_slots_top5_before': symbol_before, 'symbol_slots_top5_after': symbol_after,
        'fixed_detail': {k: {'input': rb[k]['input'], 'expected': rb[k]['expected'], 'top1': rp[k]['top1'], 'rank': rp[k]['rank'], 'category': rb[k]['category']} for k in fixed},
    }
    out['baseline']['dev_test'] = summarize([v for k, v in rb.items() if v['split'] in ('dev', 'test')])['ALL']
    out['patched']['dev_test'] = summarize([v for k, v in rp.items() if v['split'] in ('dev', 'test')])['ALL']
    os.makedirs(os.path.join(ROOT, 'reports'), exist_ok=True)
    json.dump(out, open(os.path.join(ROOT, 'reports', 'rule-fixes-eval.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    lines = ['# M2 rule/generation fixes evaluation', '',
             f'- patch: `fix/rime_ice.custom.yaml`; cases scored: {len(rb)} (11 association skipped)', '',
             '| split | n | baseline pass | patched pass | baseline recall@10 | patched recall@10 |', '|---|---|---|---|---|---|']
    for sp in ('baseline', 'dev', 'test', 'dev_test'):
        b, q = out['baseline'][sp], out['patched'][sp]
        lines.append(f"| {sp} | {b['n']} | {b['pass']} ({b['pass_rate']:.3f}) | {q['pass']} ({q['pass_rate']:.3f}) | {b['recall10']} | {q['recall10']} |")
    lines += ['', f"- emoji/symbol slots in top5: {symbol_before} -> {symbol_after}", '',
              f"- fixed: {', '.join(fixed) if fixed else 'none'}", f"- regressed: {', '.join(regressed) if regressed else 'none'}", '']
    for k in fixed:
        d = out['fixed_detail'][k]
        lines.append(f"- FIXED `{k}` [{d['category']}] `{d['input']}` -> `{d['expected']}` (top1 `{d['top1']}`, rank {d['rank']})")
    open(os.path.join(ROOT, 'reports', 'rule-fixes-eval.md'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print(json.dumps({k: out[k] for k in ('baseline', 'patched', 'fixed', 'regressed', 'symbol_slots_top5_before', 'symbol_slots_top5_after')}, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
