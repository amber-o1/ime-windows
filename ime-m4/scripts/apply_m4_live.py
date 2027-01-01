#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Apply the finalized M4 grammar config + model to the live %APPDATA%/Rime (backs up first).

Usage: apply_m4_live.py [--model FILE] [--language NAME]
Writes: rime_ice.custom.yaml (M3 fixes + grammar), copies <language>.gram, backs up old files to
ime-m4/logs/live-backup-before-grammar/.
"""
import argparse
import hashlib
import json
import os
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
M4 = HERE.parent
RIME = Path(os.environ.get("APPDATA", r"C:\Users\lenovo\AppData\Roaming")) / "Rime"
BK = M4 / "logs" / "live-backup-before-grammar"
M4_FIX = M4 / "fix" / "rime_ice.custom.yaml"

DEFAULT_MODEL = M4 / "models" / "wanxiang-lts-zh-hans.gram"
DEFAULT_LANG = "wanxiang-lts-zh-hans"

YAML_TMPL = """# ime-windows M4 rule/generation fixes + grammar model for rime_ice.
# base: M2 (emoji off, max_sentences 3) + M3 (custom_phrase aliases, en_mixed) + M4 grammar.
patch:
  # M2: emoji candidates off by default
  "switches/@3/reset": 0
  # M2: multiple whole-sentence hypotheses
  "translator/max_sentences": 3
  # M4: octagram grammar model (wanxiang LTS; see ime-m4/reports/M4-grammar-research.md)
  "grammar/language": {language}
  "grammar/collocation_max_length": 6
  "grammar/collocation_min_length": 2
  "grammar/collocation_penalty": -18
  "grammar/non_collocation_penalty": -6
  "grammar/weak_collocation_penalty": -100
  "grammar/rear_penalty": -18
  "translator/max_homophones": 8
  "translator/contextual_suggestions": false
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=str(DEFAULT_MODEL))
    ap.add_argument("--language", default=DEFAULT_LANG)
    args = ap.parse_args()
    model = Path(args.model)
    assert model.exists(), model

    BK.mkdir(parents=True, exist_ok=True)
    for f in ("custom_phrase.txt", "rime_ice.custom.yaml", "rime_ice.dict.yaml", "en_mixed.dict.yaml", "user.yaml"):
        src = RIME / f
        if src.exists() and not (BK / f).exists():
            shutil.copy2(src, BK / f)
    b = RIME / "build" / "rime_ice.schema.yaml"
    if b.exists():
        (BK / "build").mkdir(exist_ok=True)
        if not (BK / "build" / "rime_ice.schema.yaml").exists():
            shutil.copy2(b, BK / "build" / "rime_ice.schema.yaml")

    # model
    dst_model = RIME / (args.language + ".gram")
    if (not dst_model.exists()) or dst_model.stat().st_size != model.stat().st_size:
        shutil.copyfile(model, dst_model)
    # yaml (also update ime-m4/fix copy)
    text = YAML_TMPL.format(language=args.language)
    M4_FIX.write_text(text, encoding="utf-8", newline="\n")
    (RIME / "rime_ice.custom.yaml").write_text(text, encoding="utf-8", newline="\n")
    os.utime(RIME / "rime_ice.custom.yaml", None)

    print("model:", dst_model, dst_model.stat().st_size,
          "sha256:", hashlib.sha256(dst_model.read_bytes()).hexdigest()[:16])
    print("yaml written; backup at", BK)


if __name__ == "__main__":
    main()
