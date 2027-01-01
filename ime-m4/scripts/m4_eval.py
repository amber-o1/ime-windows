#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M4 evaluation harness (eval-v2.1, overlay-based).

Overlay = ime-m3 fix files (in ime-m4/fix: rime_ice.custom.yaml, rime_ice.dict.yaml,
en_mixed.dict.yaml, custom_phrase_m3_add.txt) + M4 additions (custom_phrase_m4_add.txt),
optionally grammar keys appended to rime_ice.custom.yaml via --grammar.

Usage:
  m4_eval.py --tag NAME [--grammar '{"k": v, ...}'] [--ref exp/m3ref-v21.jsonl]
  m4_eval.py --make-ref          # dump M3 state on eval-v2.1 cases -> exp/m3ref-v21.jsonl
"""
import argparse
import csv
import json
import os
import shutil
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
EXP = os.path.join(M4, "exp", "rime-m4")
FIX = os.path.join(M4, "fix")
CASES_TSV = os.path.join(M4, "exp", "all-cases-v21.tsv")
PROBES_TSV = os.path.join(M3, "data", "probes-m3.tsv")
EVAL_CSV = os.path.join(M4, "data", "eval-v2.1.csv")
REF_JSONL = os.path.join(M4, "exp", "m3ref-v21.jsonl")
PROBE_REF = os.path.join(M4, "exp", "m3-probes-v6-final.jsonl")
PRISTINE = os.path.join(ROOT, "ime-m2", "logs", "live-backup-before-rule-fix", "custom_phrase.txt")
M2_ADD = os.path.join(ROOT, "ime-m2", "fix", "custom_phrase_m2.txt")


def build_custom_phrase():
    base = open(PRISTINE, encoding="utf-8").read()
    head_end = base.index("\n\n") if "\n\n" in base else 0
    head = base[:head_end] if head_end else ""
    parts = []
    for path in (M2_ADD, os.path.join(FIX, "custom_phrase_m3_add.txt"), os.path.join(FIX, "custom_phrase_m4_add.txt")):
        if os.path.exists(path):
            parts.append(open(path, encoding="utf-8").read())
    text = base + ("" if base.endswith("\n") else "\n")
    for p in parts:
        text += p if p.endswith("\n") else p + "\n"
    seen = set()
    lines = []
    for ln in text.splitlines():
        if not ln.strip() or ln.lstrip().startswith("#"):
            continue
        if ln in seen:
            continue
        seen.add(ln)
        lines.append(ln)
    out = (head + "\n\n" if head else "") + "\n".join(lines) + "\n"
    open(os.path.join(EXP, "custom_phrase.txt"), "w", encoding="utf-8", newline="\n").write(out)


def overlay(grammar):
    src = open(os.path.join(FIX, "rime_ice.custom.yaml"), encoding="utf-8").read().rstrip("\n")
    if grammar:
        g = json.loads(grammar)
        for k, v in g.items():
            src += '\n  "%s": %s' % (k, json.dumps(v))
    dst = os.path.join(EXP, "rime_ice.custom.yaml")
    if not os.path.exists(dst) or open(dst, encoding="utf-8").read() != src + "\n":
        open(dst, "w", encoding="utf-8", newline="\n").write(src + "\n")
    os.utime(dst, None)
    for f in ("rime_ice.dict.yaml", "en_mixed.dict.yaml"):
        s = os.path.join(FIX, f)
        d = os.path.join(EXP, f)
        if not os.path.exists(d) or open(d, "rb").read() != open(s, "rb").read():
            shutil.copyfile(s, d)
            os.utime(d, None)
    build_custom_phrase()


def run_dump(rimedir, tsv, out):
    t0 = time.time()
    p = subprocess.run([DUMP, rimedir, tsv, out, "--pages", "2", "--no-emoji"],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                       encoding="utf-8", errors="replace")
    if p.returncode != 0:
        print(p.stdout[-1500:])
        raise SystemExit("rime_dump failed rc=%d" % p.returncode)
    return time.time() - t0


def load_jsonl(path):
    d = {}
    if not os.path.exists(path):
        return d
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if line:
            r = json.loads(line)
            d[r["id"]] = r
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="")
    ap.add_argument("--grammar", default="")
    ap.add_argument("--ref", default=REF_JSONL)
    ap.add_argument("--make-ref", action="store_true")
    args = ap.parse_args()

    if args.make_ref:
        el = run_dump(os.path.join(M3, "exp", "rime-m3"), CASES_TSV, REF_JSONL)
        print("ref written", REF_JSONL, "%.1fs" % el, len(load_jsonl(REF_JSONL)))
        return

    overlay(args.grammar)
    out_jsonl = os.path.join(M4, "exp", "m4-out-%s.jsonl" % args.tag)
    probe_jsonl = os.path.join(M4, "exp", "m4-probes-%s.jsonl" % args.tag)
    el_c = run_dump(EXP, CASES_TSV, out_jsonl)
    el_p = run_dump(EXP, PROBES_TSV, probe_jsonl)

    rows = list(csv.DictReader(open(EVAL_CSV, encoding="utf-8-sig", newline="")))
    cur = load_jsonl(out_jsonl)
    ref = load_jsonl(args.ref)
    pref = load_jsonl(PROBE_REF)
    pcur = load_jsonl(probe_jsonl)

    def score(d):
        out = {}
        for r in rows:
            if r["assertion"] == "shown_not_committed":
                continue
            p = d.get(r["id"])
            if p:
                out[r["id"]] = eval_lib.score_case(r, p, [c["text"] for c in p["candidates"]])
        return out

    rc = score(cur)
    rr = score(ref)

    def summ(recs, split):
        vals = [v for v in recs.values() if (split == "dev_test" and v["split"] in ("dev", "test")) or v["split"] == split]
        return eval_lib.summarize(vals)["ALL"]

    fixed = sorted(k for k in rc if rc[k]["pass"] and not rr.get(k, {}).get("pass", False))
    regressed = sorted(k for k in rc if rr.get(k, {}).get("pass", False) and not rc[k]["pass"])
    probe_top1, probe_top5 = [], []
    for pid in pref:
        b = [x["text"] for x in pref[pid]["candidates"]]
        c = [x["text"] for x in pcur.get(pid, {"candidates": []})["candidates"]]
        if b[:1] != c[:1]:
            probe_top1.append({"id": pid, "input": pref[pid]["input"], "base_top": b[:5], "cur_top": c[:5]})
        elif b[:5] != c[:5]:
            probe_top5.append({"id": pid, "input": pref[pid]["input"], "base_top5": b[:5], "cur_top5": c[:5]})

    out = {"tag": args.tag, "grammar": args.grammar, "elapsed_cases_s": round(el_c, 1), "elapsed_probes_s": round(el_p, 1),
           "ref": {sp: summ(rr, sp) for sp in ("baseline", "dev", "test", "dev_test")},
           "candidate": {sp: summ(rc, sp) for sp in ("baseline", "dev", "test", "dev_test")},
           "fixed": fixed, "regressed": regressed,
           "fixed_detail": {k: {"input": cur[k]["input"], "expected": rc[k]["expected"], "top1": rc[k]["top1"], "category": rc[k]["category"], "split": rc[k]["split"]} for k in fixed},
           "regressed_detail": {k: {"input": cur[k]["input"], "expected": rc[k]["expected"], "top1": rc[k]["top1"], "category": rc[k]["category"], "split": rc[k]["split"]} for k in regressed},
           "probe_top1_changed": probe_top1, "probe_top5_only_changed": probe_top5, "probe_total": len(pref)}
    os.makedirs(os.path.join(M4, "reports"), exist_ok=True)
    json.dump(out, open(os.path.join(M4, "reports", "m4-eval-%s.json" % args.tag), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    def line(name, d):
        return "| %s | baseline %s/%s | dev %s/%s | test %s/%s | **dev+test %s/%s (%s)** |" % (
            name, d["baseline"]["pass"], d["baseline"]["n"], d["dev"]["pass"], d["dev"]["n"], d["test"]["pass"], d["test"]["n"], d["dev_test"]["pass"], d["dev_test"]["n"], d["dev_test"]["pass_rate"])

    md = ["# M4 eval (%s)" % args.tag, "", "| 状态 | 结果 |", "|---|---|", line("M3 ref (eval-v2.1)", out["ref"]), line("candidate", out["candidate"]), ""]
    md.append("- fixed vs M3 (%d): %s" % (len(fixed), ", ".join(fixed) or "none"))
    md.append("- regressed vs M3 (%d): %s" % (len(regressed), ", ".join(regressed) or "none"))
    md.append("- probe top1 changed: %d; top5-only: %d (of %d)" % (len(probe_top1), len(probe_top5), len(pref)))
    for p in probe_top1:
        md.append("  - PROBE TOP1 `%s` (%s): `%s` -> `%s`" % (p["input"], p["id"], p["base_top"][:3], p["cur_top"][:3]))
    for p in probe_top5[:40]:
        md.append("  - probe top5 `%s` (%s): %s -> %s" % (p["input"], p["id"], p["base_top5"], p["cur_top5"]))
    for k in fixed:
        d = out["fixed_detail"][k]
        md.append("- FIXED `%s` [%s/%s] `%s` -> `%s`" % (k, d["category"], d["split"], d["input"], d["top1"]))
    for k in regressed:
        d = out["regressed_detail"][k]
        md.append("- REGRESSED `%s` [%s/%s] `%s` expected `%s` got `%s`" % (k, d["category"], d["split"], d["input"], d["expected"], d["top1"]))
    open(os.path.join(M4, "reports", "m4-eval-%s.md" % args.tag), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("ref:", line("ref", out["ref"]))
    print("cand:", line("cand", out["candidate"]), "| fixed", len(fixed), "regr", len(regressed), "| probe top1", len(probe_top1), "top5", len(probe_top5))
    print("  fixed:", fixed, "| regr:", regressed)


if __name__ == "__main__":
    main()
