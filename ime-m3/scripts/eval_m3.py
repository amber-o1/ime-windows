#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M3 offline evaluation harness.

Applies ime-m3/fix overlay to ime-m3/exp/rime-m3 (copy of M2-patched rime-ice),
runs rime_dump on eval-v2 + probes, scores against the M2 baseline and reports
fixed/regressed cases and probe side effects.

Fix overlay inputs:
  fix/rime_ice.custom.yaml      complete rime-ice custom patch (must include M2 settings)
  fix/custom_phrase_m3_add.txt  extra custom_phrase alias lines (tab separated)
  fix/lua/*.lua                 optional extra lua files copied to <exp>/lua/
  fix/*.dict.yaml               optional extra dicts copied to <exp>/

Usage: eval_m3.py [--tag NAME]
Outputs: reports/m3-eval-<tag>.{json,md}
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
M3 = os.path.dirname(HERE)
M2 = os.path.join(os.path.dirname(M3), "ime-m2")
sys.path.insert(0, os.path.join(M2, "scripts"))
from eval_lib import load_eval, load_pools, score_case, summarize, has_symbol  # noqa: E402

EXP = os.path.join(M3, "exp", "rime-m3")
FIX = os.path.join(M3, "fix")
DUMP = os.path.join(M2, "tools", "rime_dump.exe")
TSV = os.path.join(M3, "exp", "all-cases.tsv")
PROBES_TSV = os.path.join(M3, "data", "probes-m3.tsv")
BASE_JSONL = os.path.join(M3, "exp", "m2-baseline.jsonl")
PROBE_BASE = os.path.join(M3, "exp", "m2-probe-baseline.jsonl")
PRISTINE_PHRASE = os.path.join(M3, "logs", "live-backup-before-rule-fix", "custom_phrase.txt")
if not os.path.exists(PRISTINE_PHRASE):
    PRISTINE_PHRASE = os.path.join(M2, "logs", "live-backup-before-rule-fix", "custom_phrase.txt")
M2_PHRASE_ADD = os.path.join(M2, "fix", "custom_phrase_m2.txt")


def build_custom_phrase():
    base = open(PRISTINE_PHRASE, encoding="utf-8").read()
    if not base.endswith("\n"):
        base += "\n"
    add = open(M2_PHRASE_ADD, encoding="utf-8").read()
    if not add.endswith("\n"):
        add += "\n"
    add3_path = os.path.join(FIX, "custom_phrase_m3_add.txt")
    add3 = ""
    if os.path.exists(add3_path):
        add3 = open(add3_path, encoding="utf-8").read()
        if not add3.endswith("\n"):
            add3 += "\n"
    out = base + add.strip("\n") + "\n"
    # de-dup alias lines keeping order
    seen = set()
    lines = []
    for ln in (out + add3).splitlines():
        if not ln.strip() or ln.lstrip().startswith("#"):
            continue
        if ln in seen:
            continue
        seen.add(ln)
        lines.append(ln)
    # base file had leading comments; keep pristine comments head up to the '#' note line
    head_end = base.index("\n\n") if "\n\n" in base else 0
    head = base[:head_end] if head_end else ""
    text = (head + "\n\n" if head else "") + "\n".join(lines) + "\n"
    open(os.path.join(EXP, "custom_phrase.txt"), "w", encoding="utf-8", newline="\n").write(text)


def apply_overlay():
    yaml_path = os.path.join(FIX, "rime_ice.custom.yaml")
    if not os.path.exists(yaml_path):
        raise SystemExit("missing %s" % yaml_path)
    shutil.copyfile(yaml_path, os.path.join(EXP, "rime_ice.custom.yaml"))
    # force mtime newer than build output to trigger maintenance rebuild
    os.utime(os.path.join(EXP, "rime_ice.custom.yaml"), None)
    lua_dir = os.path.join(FIX, "lua")
    if os.path.isdir(lua_dir):
        os.makedirs(os.path.join(EXP, "lua"), exist_ok=True)
        for f in sorted(os.listdir(lua_dir)):
            if f.endswith(".lua"):
                dst = os.path.join(EXP, "lua", f)
                shutil.copyfile(os.path.join(lua_dir, f), dst)
                os.utime(dst, None)
    for f in sorted(os.listdir(FIX)):
        if not f.endswith(".yaml") or f == "rime_ice.custom.yaml":
            continue
        src = os.path.join(FIX, f)
        dst = os.path.join(EXP, f)
        new = open(src, "rb").read()
        old = open(dst, "rb").read() if os.path.exists(dst) else None
        if new != old:
            shutil.copyfile(src, dst)
            os.utime(dst, None)
    build_custom_phrase()


def run_dump(rimedir, tsv, out):
    p = subprocess.run([DUMP, rimedir, tsv, out, "--pages", "2", "--no-emoji"],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                       encoding="utf-8", errors="replace")
    if p.returncode != 0:
        print(p.stdout[-1200:])
        raise SystemExit("rime_dump failed rc=%d" % p.returncode)
    return p.stdout


def load_jsonl(path):
    d = {}
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if line:
            r = json.loads(line)
            d[r["id"]] = r
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="latest")
    args = ap.parse_args()
    apply_overlay()
    out_jsonl = os.path.join(M3, "exp", "m3-out-%s.jsonl" % args.tag)
    probe_jsonl = os.path.join(M3, "exp", "m3-probes-%s.jsonl" % args.tag)
    log1 = run_dump(EXP, TSV, out_jsonl)
    log2 = run_dump(EXP, PROBES_TSV, probe_jsonl)
    rows = load_eval()
    pools_base = load_pools()
    m2 = load_jsonl(BASE_JSONL)
    cur = load_jsonl(out_jsonl)

    def recs(pools):
        out = {}
        for r in rows:
            if r["assertion"] == "shown_not_committed":
                continue
            if r["id"] not in pools:
                continue
            pool = pools[r["id"]]
            out[r["id"]] = score_case(r, pool, [c["text"] for c in pool["candidates"]])
        return out

    def split_summary(recs_, split):
        if split == "dev_test":
            vals = [v for k, v in recs_.items() if v["split"] in ("dev", "test")]
        else:
            vals = [v for k, v in recs_.items() if v["split"] == split]
        return summarize(vals)["ALL"]

    r_base_orig = recs(pools_base)   # M0 rime baseline (no fixes)
    r_m2 = recs(m2)
    r_m3 = recs(cur)
    fixed_vs_m2 = sorted(k for k in r_m3 if r_m3[k]["pass"] and not r_m2[k]["pass"])
    regressed_vs_m2 = sorted(k for k in r_m3 if r_m2[k]["pass"] and not r_m3[k]["pass"])
    fixed_vs_orig = sorted(k for k in r_m3 if r_m3[k]["pass"] and not r_base_orig[k]["pass"])

    probes_base = load_jsonl(PROBE_BASE)
    probes_cur = load_jsonl(probe_jsonl)
    probe_diffs = []
    probe_top5_diffs = []
    for pid in probes_base:
        b = probes_base[pid]["candidates"]
        c = probes_cur.get(pid, {"candidates": []})["candidates"]
        bt = [x["text"] for x in b]
        ct = [x["text"] for x in c]
        if (bt[:1] != ct[:1]):
            probe_diffs.append({"id": pid, "input": probes_base[pid]["input"], "base_top": bt[:5], "cur_top": ct[:5]})
        elif bt[:5] != ct[:5]:
            probe_top5_diffs.append({"id": pid, "input": probes_base[pid]["input"], "base_top5": bt[:5], "cur_top5": ct[:5]})

    out = {
        "tag": args.tag,
        "orig": {sp: split_summary(r_base_orig, sp) for sp in ("baseline", "dev", "test", "dev_test")},
        "m2": {sp: split_summary(r_m2, sp) for sp in ("baseline", "dev", "test", "dev_test")},
        "m3": {sp: split_summary(r_m3, sp) for sp in ("baseline", "dev", "test", "dev_test")},
        "fixed_vs_m2": fixed_vs_m2,
        "regressed_vs_m2": regressed_vs_m2,
        "fixed_vs_orig": fixed_vs_orig,
        "fixed_detail": {k: {"input": r_m3[k]["input"], "expected": r_m3[k]["expected"],
                             "top1": r_m3[k]["top1"], "rank": r_m3[k]["rank"],
                             "category": r_m3[k]["category"], "split": r_m3[k]["split"]}
                         for k in fixed_vs_m2},
        "regressed_detail": {k: {"input": r_m2[k]["input"], "expected": r_m2[k]["expected"],
                                 "top1": r_m3[k]["top1"], "category": r_m2[k]["category"],
                                 "split": r_m2[k]["split"]}
                             for k in regressed_vs_m2},
        "probe_top1_changed": probe_diffs,
        "probe_top5_only_changed": probe_top5_diffs,
        "probe_total": len(probes_base),
    }
    os.makedirs(os.path.join(M3, "reports"), exist_ok=True)
    json.dump(out, open(os.path.join(M3, "reports", "m3-eval-%s.json" % args.tag), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    def line(name, d):
        return "| %s | baseline %s/%s | dev %s/%s | test %s/%s | **dev+test %s/%s (%s)** |" % (
            name, d["baseline"]["pass"], d["baseline"]["n"], d["dev"]["pass"], d["dev"]["n"],
            d["test"]["pass"], d["test"]["n"], d["dev_test"]["pass"], d["dev_test"]["n"],
            d["dev_test"]["pass_rate"])

    md = ["# M3 eval (%s)" % args.tag, "", line("clean rime", out["orig"]), line("M2 patch", out["m2"]), line("M3 patch", out["m3"]), ""]
    md.append("- fixed vs M2 (%d): %s" % (len(fixed_vs_m2), ", ".join(fixed_vs_m2) or "none"))
    md.append("- regressed vs M2 (%d): %s" % (len(regressed_vs_m2), ", ".join(regressed_vs_m2) or "none"))
    md.append("- probe top1 changed: %d; probe top5-only changed: %d (of %d)" % (len(probe_diffs), len(probe_top5_diffs), out["probe_total"]))
    for p in probe_diffs:
        md.append("  - PROBE TOP1 `%s` (%s): `%s` -> `%s`" % (p["input"], p["id"], p["base_top"][:3], p["cur_top"][:3]))
    for p in probe_top5_diffs[:30]:
        md.append("  - probe top5 `%s` (%s): %s -> %s" % (p["input"], p["id"], p["base_top5"], p["cur_top5"]))
    for k in fixed_vs_m2:
        d = out["fixed_detail"][k]
        md.append("- FIXED `%s` [%s/%s] `%s` -> top1 `%s`" % (k, d["category"], d["split"], d["input"], d["top1"]))
    for k in regressed_vs_m2:
        d = out["regressed_detail"][k]
        md.append("- REGRESSED `%s` [%s/%s] `%s` expected `%s` got `%s`" % (k, d["category"], d["split"], d["input"], d["expected"], d["top1"]))
    open(os.path.join(M3, "reports", "m3-eval-%s.md" % args.tag), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md[:8]))
    print("probe_top1_changed=%d probe_top5_changed=%d" % (len(probe_diffs), len(probe_top5_diffs)))
    if len(regressed_vs_m2):
        print("REGRESSED:", regressed_vs_m2)


if __name__ == "__main__":
    main()
