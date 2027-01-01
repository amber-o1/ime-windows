#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M4 offline evaluation harness (grammar model / corpus experiments).

Does NOT modify the exp dir: expects the caller to have prepared <exp>/rime_ice.custom.yaml
and any model files. Runs rime_dump on eval-v2 cases and probes, then scores against:
  - eval reference: ime-m2/data/eval-v2.csv (or --eval-csv override)
  - baseline jsonl: --ref-jsonl (default ime-m3/exp/m3-out-v6-final.jsonl = M3 state)
  - probe baseline: --probe-ref (default ime-m3/exp/m3-probes-v6-final.jsonl)

Usage: eval_m4.py --tag NAME [--exp DIR] [--ref-jsonl FILE] [--probe-ref FILE]
Outputs: ime-m4/reports/m4-eval-<tag>.{json,md} and ime-m4/exp/m4-out-<tag>.jsonl
"""
import argparse
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
M4 = os.path.dirname(HERE)
ROOT = os.path.dirname(M4)
M3 = os.path.join(ROOT, "ime-m3")
M2 = os.path.join(ROOT, "ime-m2")
sys.path.insert(0, os.path.join(M2, "scripts"))
import eval_lib  # noqa: E402

DUMP = os.path.join(M2, "tools", "rime_dump.exe")
CASES_TSV = os.path.join(M3, "exp", "all-cases.tsv")
PROBES_TSV = os.path.join(M3, "data", "probes-m3.tsv")


def load_jsonl(path):
    d = {}
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if line:
            r = json.loads(line)
            d[r["id"]] = r
    return d


def run_dump(rimedir, tsv, out):
    t0 = time.time()
    p = subprocess.run([DUMP, rimedir, tsv, out, "--pages", "2", "--no-emoji"],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                       encoding="utf-8", errors="replace")
    el = time.time() - t0
    if p.returncode != 0:
        print(p.stdout[-1500:])
        raise SystemExit("rime_dump failed rc=%d" % p.returncode)
    return el, p.stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--exp", default=os.path.join(M4, "exp", "rime-m4gram"))
    ap.add_argument("--ref-jsonl", default=os.path.join(M4, "exp", "m3-out-v6-final.jsonl"))
    ap.add_argument("--probe-ref", default=os.path.join(M4, "exp", "m3-probes-v6-final.jsonl"))
    ap.add_argument("--cases", default=CASES_TSV)
    ap.add_argument("--probes", default=PROBES_TSV)
    ap.add_argument("--eval-csv", default="")
    ap.add_argument("--no-dump", action="store_true")
    args = ap.parse_args()

    out_jsonl = os.path.join(M4, "exp", "m4-out-%s.jsonl" % args.tag)
    probe_jsonl = os.path.join(M4, "exp", "m4-probes-%s.jsonl" % args.tag)
    el_cases = el_probes = 0.0
    if not args.no_dump:
        el_cases, _ = run_dump(args.exp, args.cases, out_jsonl)
        el_probes, _ = run_dump(args.exp, args.probes, probe_jsonl)
    rows = eval_lib.load_eval()
    if args.eval_csv:
        import csv
        rows = list(csv.DictReader(open(args.eval_csv, encoding="utf-8-sig", newline="")))
    cur = load_jsonl(out_jsonl)
    ref = load_jsonl(args.ref_jsonl)
    if not os.path.exists(args.probe_ref):
        raise SystemExit("missing probe ref %s" % args.probe_ref)
    pref = load_jsonl(args.probe_ref)
    pcur = load_jsonl(probe_jsonl)

    recs = {}
    for r in rows:
        if r["assertion"] == "shown_not_committed":
            continue
        p = cur.get(r["id"])
        if not p:
            continue
        recs[r["id"]] = eval_lib.score_case(r, p, [c["text"] for c in p["candidates"]])

    def summ(split):
        vals = [v for v in recs.values() if (split == "dev_test" and v["split"] in ("dev", "test")) or v["split"] == split]
        return eval_lib.summarize(vals)["ALL"]

    def recs_of(d):
        out = {}
        for r in rows:
            if r["assertion"] == "shown_not_committed":
                continue
            p = d.get(r["id"])
            if not p:
                continue
            out[r["id"]] = eval_lib.score_case(r, p, [c["text"] for c in p["candidates"]])
        return out

    r_ref = recs_of(ref)
    fixed = sorted(k for k in recs if recs[k]["pass"] and not r_ref.get(k, {}).get("pass", False))
    regressed = sorted(k for k in recs if r_ref.get(k, {}).get("pass", False) and not recs[k]["pass"])

    probe_top1 = []
    probe_top5 = []
    for pid in pref:
        b = [x["text"] for x in pref[pid]["candidates"]]
        c = [x["text"] for x in pcur.get(pid, {"candidates": []})["candidates"]]
        if b[:1] != c[:1]:
            probe_top1.append({"id": pid, "input": pref[pid]["input"], "base_top": b[:5], "cur_top": c[:5]})
        elif b[:5] != c[:5]:
            probe_top5.append({"id": pid, "input": pref[pid]["input"], "base_top5": b[:5], "cur_top5": c[:5]})

    out = {
        "tag": args.tag,
        "exp": args.exp,
        "elapsed_cases_s": round(el_cases, 2),
        "elapsed_probes_s": round(el_probes, 2),
        "summary": {sp: summ(sp) for sp in ("baseline", "dev", "test", "dev_test")},
        "ref_summary": {sp: (lambda vals: eval_lib.summarize(vals)["ALL"] if vals else {})([v for v in r_ref.values() if (sp == "dev_test" and v["split"] in ("dev", "test")) or v["split"] == sp]) for sp in ("baseline", "dev", "test", "dev_test")},
        "fixed": fixed,
        "regressed": regressed,
        "fixed_detail": {k: {"input": cur[k]["input"], "expected": recs[k]["expected"], "top1": recs[k]["top1"], "rank": recs[k]["rank"], "category": recs[k]["category"], "split": recs[k]["split"]} for k in fixed},
        "regressed_detail": {k: {"input": cur[k]["input"], "expected": recs[k]["expected"], "top1": recs[k]["top1"], "category": recs[k]["category"], "split": recs[k]["split"]} for k in regressed},
        "probe_top1_changed": probe_top1,
        "probe_top5_only_changed": probe_top5,
        "probe_total": len(pref),
    }
    os.makedirs(os.path.join(M4, "reports"), exist_ok=True)
    json.dump(out, open(os.path.join(M4, "reports", "m4-eval-%s.json" % args.tag), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    def line(name, d):
        return "| %s | baseline %s/%s | dev %s/%s | test %s/%s | **dev+test %s/%s (%s)** |" % (
            name, d["baseline"]["pass"], d["baseline"]["n"], d["dev"]["pass"], d["dev"]["n"],
            d["test"]["pass"], d["test"]["n"], d["dev_test"]["pass"], d["dev_test"]["n"], d["dev_test"]["pass_rate"])

    md = ["# M4 eval (%s)" % args.tag, "",
          "- exp: `%s`" % args.exp,
          "- dump time: cases %.1fs (%d), probes %.1fs (%d)" % (el_cases, len(cur), el_probes, len(pcur)),
          "", "| 状态 | 结果 |", "|---|---|", line("M3 ref (v6-final)", out["ref_summary"]), line("candidate", out["summary"]), ""]
    md.append("- fixed (%d): %s" % (len(fixed), ", ".join(fixed) or "none"))
    md.append("- regressed (%d): %s" % (len(regressed), ", ".join(regressed) or "none"))
    md.append("- probe top1 changed: %d; probe top5-only changed: %d (of %d)" % (len(probe_top1), len(probe_top5), out["probe_total"]))
    for p in probe_top1:
        md.append("  - PROBE TOP1 `%s` (%s): `%s` -> `%s`" % (p["input"], p["id"], p["base_top"][:3], p["cur_top"][:3]))
    for p in probe_top5[:40]:
        md.append("  - probe top5 `%s` (%s): %s -> %s" % (p["input"], p["id"], p["base_top5"], p["cur_top5"]))
    for k in fixed:
        d = out["fixed_detail"][k]
        md.append("- FIXED `%s` [%s/%s] `%s` -> top1 `%s`" % (k, d["category"], d["split"], d["input"], d["top1"]))
    for k in regressed:
        d = out["regressed_detail"][k]
        md.append("- REGRESSED `%s` [%s/%s] `%s` expected `%s` got `%s`" % (k, d["category"], d["split"], d["input"], d["expected"], d["top1"]))
    open(os.path.join(M4, "reports", "m4-eval-%s.md" % args.tag), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md[:9]))
    print("probe_top1_changed=%d probe_top5_changed=%d" % (len(probe_top1), len(probe_top5)))


if __name__ == "__main__":
    main()
