#!/usr/bin/env python3
"""Stage the ime-windows M5 distribution and build the base NSIS installer.

M5 base = M3 runtime + M4 quick fixes. Grammar model (wanxiang) is NOT bundled;
it ships as a separate optional component installer (build_grammar_installer.py).

  * preset/rime-ice: rime_ice.custom.yaml (M3, no grammar), rime_ice.dict.yaml
    (imports en_mixed), en_mixed.dict.yaml, custom_phrase.txt (pristine + M2 +
    M3 alias table + M4 aliases) -> used for fresh installs
  * preset/m2-fix, preset/m3-fix: same as M3 installer (idempotent upgrade)
  * preset/m4-fix: custom_phrase_m4_add.txt (M4 alias lines, idempotent append)

Outputs:
  ime-m5/packaging/stage
  ime-m5/dist/ime-windows-0.18.0.0-m5-setup.exe
  ime-m5/dist/SHA256SUMS.txt / build-info.json / makensis.log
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
M2 = WS / "ime-m2"
M3 = WS / "ime-m3"
M4 = WS / "ime-m4"
OUT = M0 / "upstream" / "weasel" / "output"
RIME_ICE = M0 / "upstream" / "rime-ice"
STAGE = PKG / "stage"
DIST = M5 / "dist"
ASSETS = PKG / "assets"
NSI = PKG / "install-m5.nsi"
MAKENSIS = M0 / "deps" / "nsis" / "nsis-3.10" / "Bin" / "makensis.exe"

PRODUCT_VERSION = "0.18.0.0-m5"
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

PRISTINE_PHRASE = M2 / "logs" / "live-backup-before-rule-fix" / "custom_phrase.txt"
M2_PHRASE_ADD = M2 / "fix" / "custom_phrase_m2.txt"
M3_PHRASE_ADD = M3 / "fix" / "custom_phrase_m3_add.txt"
M4_PHRASE_ADD = M4 / "fix" / "custom_phrase_m4_add.txt"
M3_YAML = M3 / "fix" / "rime_ice.custom.yaml"          # base config (no grammar)
M3_DICT = M3 / "fix" / "rime_ice.dict.yaml"
M3_EN_MIXED = M3 / "fix" / "en_mixed.dict.yaml"


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def copy_file(src: Path, dst: Path):
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def build_custom_phrase_text():
    base = PRISTINE_PHRASE.read_text(encoding="utf-8")
    head_end = base.index("\n\n")
    head = base[:head_end]
    lines = []
    seen = set()
    for src_text in (base[head_end:], M2_PHRASE_ADD.read_text(encoding="utf-8"),
                     M3_PHRASE_ADD.read_text(encoding="utf-8"),
                     M4_PHRASE_ADD.read_text(encoding="utf-8")):
        for ln in src_text.splitlines():
            if not ln.strip() or ln.lstrip().startswith("#"):
                continue
            if ln in seen:
                continue
            seen.add(ln)
            lines.append(ln)
    return head + "\n\n" + "\n".join(lines) + "\n"


def stage_payload():
    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir(parents=True)

    for name in BIN_FILES:
        copy_file(OUT / name, STAGE / name)
    for name in WIN32_FILES:
        copy_file(OUT / "Win32" / name, STAGE / "Win32" / name)
    copy_file(OUT / "data" / "weasel.yaml", STAGE / "data" / "weasel.yaml")
    copy_file(OUT / "data" / "essay.txt", STAGE / "data" / "essay.txt")
    for f in sorted((OUT / "data" / "opencc").iterdir()):
        if f.is_file():
            copy_file(f, STAGE / "data" / "opencc" / f.name)

    preset_dst = STAGE / "preset" / "rime-ice"
    for src in sorted(RIME_ICE.rglob("*")):
        rel = src.relative_to(RIME_ICE)
        if any(part in RIME_ICE_EXCLUDE for part in rel.parts):
            continue
        if src.is_dir():
            continue
        copy_file(src, preset_dst / rel)

    # fresh-install overlay: M3 config (NO grammar) + phrase incl. M4 aliases
    copy_file(M3_YAML, preset_dst / "rime_ice.custom.yaml")
    copy_file(M3_DICT, preset_dst / "rime_ice.dict.yaml")
    copy_file(M3_EN_MIXED, preset_dst / "en_mixed.dict.yaml")
    (preset_dst / "custom_phrase.txt").write_text(build_custom_phrase_text(), encoding="utf-8", newline="\n")

    # upgrade payloads
    copy_file(M3_YAML, STAGE / "preset" / "m2-fix" / "rime_ice.custom.yaml")
    copy_file(M2_PHRASE_ADD, STAGE / "preset" / "m2-fix" / "custom_phrase_m2.txt")
    m3fix = STAGE / "preset" / "m3-fix"
    copy_file(M3_YAML, m3fix / "rime_ice.custom.yaml")
    copy_file(M3_DICT, m3fix / "rime_ice.dict.yaml")
    copy_file(M3_EN_MIXED, m3fix / "en_mixed.dict.yaml")
    copy_file(M3_PHRASE_ADD, m3fix / "custom_phrase_m3_add.txt")
    m4fix = STAGE / "preset" / "m4-fix"
    copy_file(M4_PHRASE_ADD, m4fix / "custom_phrase_m4_add.txt")

    # docs
    copy_file(M0 / "upstream" / "weasel" / "LICENSE.txt", STAGE / "LICENSE.txt")
    copy_file(ASSETS / "README.txt", STAGE / "README.txt")
    copy_file(ASSETS / "THIRD-PARTY-NOTICES.md", STAGE / "THIRD-PARTY-NOTICES.md")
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
    (DIST / "makensis.log").write_text(proc.stdout, encoding="utf-8")
    if proc.returncode != 0:
        print(proc.stdout[-4000:])
        raise SystemExit(f"makensis failed with exit code {proc.returncode}")
    print("\n".join(proc.stdout.strip().splitlines()[-6:]))


def summarize():
    installer = DIST / f"ime-windows-{PRODUCT_VERSION}-setup.exe"
    if not installer.exists():
        raise SystemExit("installer was not produced")
    digest = sha256_file(installer)
    (DIST / "SHA256SUMS.txt").write_text(f"{digest}  {installer.name}\n", encoding="utf-8")
    stage_files = [p for p in STAGE.rglob("*") if p.is_file()]
    stage_bytes = sum(p.stat().st_size for p in stage_files)
    cp_text = (STAGE / "preset" / "rime-ice" / "custom_phrase.txt").read_text(encoding="utf-8")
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
        "base_config": "M3 (no grammar); grammar model ships as separate optional component",
        "m4_fix": {
            "source": "ime-m4/fix/custom_phrase_m4_add.txt (branch m4)",
            "aliases": ["明天见/mingtianjia", "中国/znogguo"],
            "marker": "znogguo (substring-unique in combined phrase table)",
            "phrase_lines": sum(1 for ln in cp_text.splitlines() if ln and not ln.startswith("#")),
        },
    }
    (DIST / "build-info.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(info, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    stage_payload()
    run_makensis()
    summarize()
