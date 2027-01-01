#!/usr/bin/env python3
"""Stage the ime-windows M2 distribution and build the NSIS installer.

Same payload as M1 (Weasel binaries + librime 1.19.1 + rime-ice preset), plus
the M2 rule/generation fixes:
  * preset/rime-ice/rime_ice.custom.yaml and custom_phrase.txt (with 5 aliases)
    -> used for fresh installs
  * preset/m2-fix/ (yaml + alias lines) -> NSIS installs them idempotently into
    an existing %APPDATA%\\Rime during upgrade

Inputs (read-only):
  ime-m0/upstream/weasel/output   built Weasel binaries + data
  ime-m0/upstream/rime-ice        preset input method (pinned 1b6b7d8f)
  ime-m0/downloads, ime-m0/deps   pinned third-party data and NSIS 3.10
  ime-m2/fix                      M2 rule-fix overlay

Outputs:
  ime-m2/packaging/stage            staged installer payload
  ime-m2/dist/ime-windows-0.18.0.0-m2-setup.exe
  ime-m2/dist/SHA256SUMS.txt
  ime-m2/dist/build-info.json
"""
import hashlib
import json
import shutil
import subprocess
import time
from pathlib import Path

PKG = Path(__file__).resolve().parent
M2 = PKG.parent
WS = M2.parent
M0 = WS / "ime-m0"
OUT = M0 / "upstream" / "weasel" / "output"
RIME_ICE = M0 / "upstream" / "rime-ice"
FIX = M2 / "fix"
STAGE = PKG / "stage"
DIST = M2 / "dist"
ASSETS = PKG / "assets"
NSI = PKG / "install-m2.nsi"
MAKENSIS = M0 / "deps" / "nsis" / "nsis-3.10" / "Bin" / "makensis.exe"

PRODUCT_VERSION = "0.18.0.0-m2"
WEASEL_VERSION = "0.18.0"
WEASEL_BUILD = "0"

BIN_FILES = [
    "WeaselServer.exe", "WeaselDeployer.exe", "WeaselSetup.exe",
    "rime.dll", "WinSparkle.dll", "weasel.dll", "weaselx64.dll",
    "7z.exe", "7z.dll", "curl.exe", "curl-ca-bundle.crt",
    "start_service.bat", "stop_service.bat",
    "WeaselLanguageProfile.ps1", "check_windows_version.js",
]
WIN32_FILES = ["WeaselServer.exe", "WeaselDeployer.exe", "rime.dll", "WinSparkle.dll"]

RIME_ICE_EXCLUDE = {".github", ".gitignore", "build", "AGENTS.md"}


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def copy_file(src: Path, dst: Path):
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def stage_payload():
    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir(parents=True)

    # 1) binaries + helper scripts at stage root
    for name in BIN_FILES:
        copy_file(OUT / name, STAGE / name)
    # 2) Win32 (32-bit OS) binaries
    for name in WIN32_FILES:
        copy_file(OUT / "Win32" / name, STAGE / "Win32" / name)
    # 3) shared data
    copy_file(OUT / "data" / "weasel.yaml", STAGE / "data" / "weasel.yaml")
    copy_file(OUT / "data" / "essay.txt", STAGE / "data" / "essay.txt")
    for f in sorted((OUT / "data" / "opencc").iterdir()):
        if f.is_file():
            copy_file(f, STAGE / "data" / "opencc" / f.name)
    # 4) rime-ice preset
    preset_dst = STAGE / "preset" / "rime-ice"
    for src in sorted(RIME_ICE.rglob("*")):
        rel = src.relative_to(RIME_ICE)
        if any(part in RIME_ICE_EXCLUDE for part in rel.parts):
            continue
        if src.is_dir():
            continue
        copy_file(src, preset_dst / rel)
    # 4b) M2 rule-fix overlay into the preset (fresh installs)
    fix_yaml = FIX / "rime_ice.custom.yaml"
    fix_phrases = FIX / "custom_phrase_m2.txt"
    for required in (fix_yaml, fix_phrases):
        if not required.exists():
            raise FileNotFoundError(f"missing M2 fix file: {required}")
    copy_file(fix_yaml, preset_dst / "rime_ice.custom.yaml")
    cp_txt = preset_dst / "custom_phrase.txt"
    base = cp_txt.read_text(encoding="utf-8")
    add = fix_phrases.read_text(encoding="utf-8")
    marker = "jintiantianqihenha"
    if marker not in base:
        if not base.endswith("\n"):
            base += "\n"
        cp_txt.write_text(base + add, encoding="utf-8", newline="\n")
    # 4c) M2 fix files for idempotent upgrade of existing user data
    copy_file(fix_yaml, STAGE / "preset" / "m2-fix" / "rime_ice.custom.yaml")
    copy_file(fix_phrases, STAGE / "preset" / "m2-fix" / "custom_phrase_m2.txt")
    # 5) docs
    copy_file(M0 / "upstream" / "weasel" / "LICENSE.txt", STAGE / "LICENSE.txt")
    copy_file(ASSETS / "README.txt", STAGE / "README.txt")
    copy_file(ASSETS / "THIRD-PARTY-NOTICES.md", STAGE / "THIRD-PARTY-NOTICES.md")
    # 6) third-party license texts
    lic = {
        "rime-ice-GPL-3.0.txt": RIME_ICE / "LICENSE",
        "rime-essay-LGPL-3.0.txt": M0 / "downloads" / "rime-essay" / "LICENSE",
        "librime-BSD-3-Clause.txt": M0 / "upstream" / "weasel" / "librime" / "LICENSE",
        "OpenCC-Apache-2.0.txt": M0 / "downloads" / "opencc-portable" / "LICENSE.txt",
        "WinSparkle-MIT.txt": ASSETS / "licenses" / "WinSparkle-MIT.txt",
        "7-Zip-LGPL.txt": OUT / "7-zip-license.txt",
        "curl.txt": OUT / "COPYING-curl.txt",
        "Boost-BSL-1.0.txt": M0 / "upstream" / "weasel" / "deps" / "boost_1_84_0" / "LICENSE_1_0.txt",
    }
    for name, src in lic.items():
        if not src.exists():
            raise FileNotFoundError(f"missing license source: {src}")
        copy_file(src, STAGE / "licenses" / name)


def run_makensis():
    if not MAKENSIS.exists():
        raise FileNotFoundError(f"makensis not found: {MAKENSIS}")
    DIST.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(MAKENSIS), "/V3",
        f"/DWEASEL_VERSION={WEASEL_VERSION}",
        f"/DWEASEL_BUILD={WEASEL_BUILD}",
        f"/DPRODUCT_VERSION={PRODUCT_VERSION}",
        str(NSI),
    ]
    proc = subprocess.run(cmd, cwd=str(PKG), stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    log = DIST / "makensis.log"
    log.write_text(proc.stdout, encoding="utf-8")
    if proc.returncode != 0:
        print(proc.stdout[-4000:])
        raise SystemExit(f"makensis failed with exit code {proc.returncode}")
    print(proc.stdout.strip().splitlines()[-6:])


def summarize():
    installer = DIST / f"ime-windows-{PRODUCT_VERSION}-setup.exe"
    if not installer.exists():
        raise SystemExit("installer was not produced")
    digest = sha256_file(installer)
    (DIST / "SHA256SUMS.txt").write_text(f"{digest}  {installer.name}\n", encoding="utf-8")
    stage_files = [p for p in STAGE.rglob("*") if p.is_file()]
    stage_bytes = sum(p.stat().st_size for p in stage_files)
    info = {
        "product_version": PRODUCT_VERSION,
        "weasel_version": WEASEL_VERSION,
        "build": WEASEL_BUILD,
        "built_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "installer": installer.name,
        "installer_bytes": installer.stat().st_size,
        "installer_sha256": digest,
        "stage_files": len(stage_files),
        "stage_bytes": stage_bytes,
        "makensis": str(MAKENSIS),
        "m2_fix": {
            "source": "ime-m2/fix (repo: https://github.com/amber-o1/ime-windows, branch m2-offline)",
            "config": "rime_ice.custom.yaml (emoji reset 0, max_sentences 3)",
            "phrase_aliases": ["中国/zhonggu", "北京/beijin", "你好/niho", "你好/nihap", "今天天气很好/jintiantianqihenha"],
        },
    }
    (DIST / "build-info.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(info, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    stage_payload()
    run_makensis()
    summarize()
