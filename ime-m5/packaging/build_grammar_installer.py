#!/usr/bin/env python3
"""Stage and build the optional wanxiang grammar model component installer.

Stage: stage/grammar/{wanxiang-lts-zh-hans.gram, rime_ice.custom.yaml, NOTICE-wanxiang.txt}
Out:   ime-m5/dist/ime-windows-0.18.0.0-m5-grammar-wanxiang-setup.exe (+ SHA256SUMS / build-info-grammar.json)
"""
import hashlib
import json
import shutil
import subprocess
import time
from pathlib import Path

PKG = Path(__file__).resolve().parent
M5 = PKG.parent
WS = M5.parent
M0 = WS / "ime-m0"
M3 = WS / "ime-m3"
M4 = WS / "ime-m4"
STAGE = PKG / "stage" / "grammar"
DIST = M5 / "dist"
MAKENSIS = M0 / "deps" / "nsis" / "nsis-3.10" / "Bin" / "makensis.exe"

MODEL = M4 / "models" / "wanxiang-lts-zh-hans.gram"
GRAM_YAML = M4 / "fix" / "rime_ice.custom.yaml"
NOTICE = PKG / "assets" / "NOTICE-wanxiang.txt"
NSI = PKG / "install-m5-grammar.nsi"
PRODUCT_VERSION = "0.18.0.0-m5"
EXPECTED_SIZE = 383997996


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def stage():
    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir(parents=True)
    shutil.copyfile(MODEL, STAGE / "wanxiang-lts-zh-hans.gram")
    shutil.copyfile(GRAM_YAML, STAGE / "rime_ice.custom.yaml")
    shutil.copyfile(NOTICE, STAGE / "NOTICE-wanxiang.txt")
    size = (STAGE / "wanxiang-lts-zh-hans.gram").stat().st_size
    if size != EXPECTED_SIZE:
        raise SystemExit(f"grammar model size mismatch: {size} != {EXPECTED_SIZE}")
    return size


def build():
    DIST.mkdir(parents=True, exist_ok=True)
    cmd = [str(MAKENSIS), "/V3", f"/DPRODUCT_VERSION={PRODUCT_VERSION}", str(NSI)]
    proc = subprocess.run(cmd, cwd=str(PKG), stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    (DIST / "makensis-grammar.log").write_text(proc.stdout, encoding="utf-8")
    if proc.returncode != 0:
        print(proc.stdout[-4000:])
        raise SystemExit(f"makensis failed with exit code {proc.returncode}")
    print("\n".join(proc.stdout.strip().splitlines()[-6:]))


def summarize():
    inst = DIST / f"ime-windows-{PRODUCT_VERSION}-grammar-wanxiang-setup.exe"
    if not inst.exists():
        raise SystemExit("grammar installer was not produced")
    digest = sha256_file(inst)
    (DIST / "SHA256SUMS-grammar.txt").write_text(f"{digest}  {inst.name}\n", encoding="utf-8")
    info = {
        "product_version": PRODUCT_VERSION,
        "installer": inst.name,
        "installer_bytes": inst.stat().st_size,
        "installer_sha256": digest,
        "model": {
            "name": "wanxiang-lts-zh-hans.gram",
            "bytes": EXPECTED_SIZE,
            "sha256": sha256_file(STAGE / "wanxiang-lts-zh-hans.gram"),
            "source": "https://github.com/amzxyz/RIME-LMDG/releases/download/LTS/wanxiang-lts-zh-hans.gram",
            "license": "CC-BY-4.0 (attribution; corpus = author-declared 32-48 GB mixed web corpora; redistribution pending legal review)",
        },
        "config": "rime_ice.custom.yaml (M4 grammar keys: recipe penalties + collocation_penalty -18 + max_homophones 8)",
        "built_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    }
    (DIST / "build-info-grammar.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(info, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    stage()
    build()
    summarize()
