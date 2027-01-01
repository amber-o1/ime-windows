#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Patch the Trime v3.3.13 working copy into ime-windows mobile edition.

1. Resolve broken symlink text-files in app/src/main/assets/shared to real files.
2. Overlay the M5 preset (rime-ice + M2/M3/M4 fixes) into assets/shared.
3. Bundle the wanxiang grammar model (.gram) + M4 grammar config.
4. Keep Trime's own trime.yaml / tongwenfeng theme / punctuation / symbols / key_bindings.
"""
import shutil
import sys
from pathlib import Path

TRIME = Path(r"E:\android-build\trime")
SHARED = TRIME / "app" / "src" / "main" / "assets" / "shared"
WS = Path(r"E:\WorkBuddyData\2026-12-31-10-48-41")
PRESET = WS / "ime-m5" / "packaging" / "stage" / "preset" / "rime-ice"
GRAM = WS / "ime-m4" / "models" / "wanxiang-lts-zh-hans.gram"

# files we replace with our own versions (default.yaml = rime-ice schema list)
OURS_REPLACE = ["default.yaml"]
# symlink-like files to keep as Trime/prelude (resolve to real content)
KEEP_SYMLINKS = ["key_bindings.yaml", "punctuation.yaml", "symbols.yaml", "essay.txt",
                 "luna_pinyin.dict.yaml", "luna_pinyin.schema.yaml",
                 "luna_pinyin_fluency.schema.yaml", "luna_pinyin_simp.schema.yaml",
                 "luna_pinyin_tw.schema.yaml", "luna_quanpin.schema.yaml",
                 "pinyin.yaml", "stroke.dict.yaml", "stroke.schema.yaml",
                 "pinyin_simp.custom.yaml", "pinyin_simp.dict.yaml", "pinyin_simp.schema.yaml"]


def resolve_symlink_file(f: Path) -> bool:
    """If f is a broken symlink text file (42-100 bytes, contains relative path), replace with target content."""
    try:
        text = f.read_text(encoding="utf-8")
    except Exception:
        return False
    target = (f.parent / text).resolve()
    if target.exists() and target.is_file() and target != f:
        shutil.copyfile(target, f)
        return True
    return False


def copy_tree(src: Path, dst: Path):
    dst.mkdir(parents=True, exist_ok=True)
    for p in src.rglob("*"):
        if p.is_file():
            rel = p.relative_to(src)
            (dst / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, dst / rel)


def main():
    if not SHARED.exists():
        raise SystemExit(f"missing {SHARED}")
    # 1. resolve symlink text files (keep Trime defaults)
    ok, fail = [], []
    for name in KEEP_SYMLINKS:
        f = SHARED / name
        if f.exists() and resolve_symlink_file(f):
            ok.append(name)
        else:
            fail.append(name)
    print("symlinks resolved:", ok)
    print("symlinks NOT resolved (check manually):", [x for x in fail if (SHARED / x).exists()])

    # 2. replace default.yaml with ours (schema list -> rime_ice etc.)
    shutil.copyfile(PRESET / "default.yaml", SHARED / "default.yaml")
    print("default.yaml <- rime-ice")

    # 3. overlay M5 preset into shared (schema, dicts, lua, opencc, custom_phrase, en_mixed...)
    overlay_files = [
        "rime_ice.schema.yaml", "rime_ice.dict.yaml", "custom_phrase.txt",
    ]
    for name in overlay_files:
        shutil.copyfile(PRESET / name, SHARED / name)
    for d in ("cn_dicts", "en_dicts", "opencc", "lua"):
        copy_tree(PRESET / d, SHARED / d)
    print("M5 preset overlay done")

    # 4. grammar model + M4 grammar config
    shutil.copyfile(GRAM, SHARED / "wanxiang-lts-zh-hans.gram")
    shutil.copyfile(WS / "ime-m4" / "fix" / "rime_ice.custom.yaml", SHARED / "rime_ice.custom.yaml")
    print("grammar model + config bundled")

    total = sum(f.stat().st_size for f in SHARED.rglob("*") if f.is_file())
    print(f"assets/shared total: {total/1e6:.1f} MB, files: {sum(1 for f in SHARED.rglob('*') if f.is_file())}")


if __name__ == "__main__":
    main()
