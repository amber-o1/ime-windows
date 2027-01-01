#!/usr/bin/env python3
"""Build the M5 all-in-one installer (base + wanxiang grammar model in one exe).

Reuses build_installer.stage_payload() for the base stage, adds stage/grammar/,
then runs makensis on install-m5-allinone.nsi.
Out: ime-m5/dist/ime-windows-0.18.0.0-m5-allinone-setup.exe
"""
import json
import shutil
import subprocess
import time
from pathlib import Path

import build_installer as bi

PKG = Path(__file__).resolve().parent
DIST = bi.DIST
MAKENSIS = bi.MAKENSIS
NSI = PKG / "install-m5-allinone.nsi"
GRAM_STAGE = bi.STAGE / "grammar"


def sha256_file(p: Path) -> str:
    return bi.sha256_file(p)


def stage():
    # Reuse the existing base stage produced by build_installer.py (17:52 run,
    # sources unchanged). Only add stage/grammar/ on top; avoid the bulk rmtree.
    if not (bi.STAGE / "preset" / "rime-ice" / "custom_phrase.txt").exists():
        bi.stage_payload()  # full re-stage (triggers bulk-delete confirmation)
    model = PKG.parent.parent / "ime-m4" / "models" / "wanxiang-lts-zh-hans.gram"
    if GRAM_STAGE.exists():
        shutil.rmtree(GRAM_STAGE)
    GRAM_STAGE.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(model, GRAM_STAGE / "wanxiang-lts-zh-hans.gram")
    shutil.copyfile(PKG.parent.parent / "ime-m4" / "fix" / "rime_ice.custom.yaml",
                    GRAM_STAGE / "rime_ice.custom.yaml")
    shutil.copyfile(PKG / "assets" / "NOTICE-wanxiang.txt", GRAM_STAGE / "NOTICE-wanxiang.txt")
    size = (GRAM_STAGE / "wanxiang-lts-zh-hans.gram").stat().st_size
    if size != 383997996:
        raise SystemExit(f"grammar size mismatch: {size}")


def build():
    cmd = [str(MAKENSIS), "/V3",
           f"/DWEASEL_VERSION={bi.WEASEL_VERSION}",
           f"/DWEASEL_BUILD={bi.WEASEL_BUILD}",
           f"/DPRODUCT_VERSION={bi.PRODUCT_VERSION}",
           str(NSI)]
    proc = subprocess.run(cmd, cwd=str(PKG), stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    (DIST / "makensis-allinone.log").write_text(proc.stdout, encoding="utf-8")
    if proc.returncode != 0:
        print(proc.stdout[-4000:])
        raise SystemExit(f"makensis failed with exit code {proc.returncode}")
    print("\n".join(proc.stdout.strip().splitlines()[-6:]))


def summarize():
    inst = DIST / f"ime-windows-{bi.PRODUCT_VERSION}-allinone-setup.exe"
    if not inst.exists():
        raise SystemExit("all-in-one installer was not produced")
    digest = sha256_file(inst)
    (DIST / "SHA256SUMS-allinone.txt").write_text(f"{digest}  {inst.name}\n", encoding="utf-8")
    info = {
        "product_version": bi.PRODUCT_VERSION,
        "installer": inst.name,
        "installer_bytes": inst.stat().st_size,
        "installer_sha256": digest,
        "includes": ["base M5 (M3+M4 fixes, no grammar)", "wanxiang-lts-zh-hans.gram 383997996 B (CC-BY-4.0)"],
        "model_sha256": sha256_file(GRAM_STAGE / "wanxiang-lts-zh-hans.gram"),
        "built_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    }
    (DIST / "build-info-allinone.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(info, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    stage()
    build()
    summarize()
