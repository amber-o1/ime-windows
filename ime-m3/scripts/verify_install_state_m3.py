#!/usr/bin/env python3
"""Re-evaluate the 5 M3 install-test checks that failed due to substring counting.

The original install_test_m3.ps1 used Get-Count (substring) for markers:
  * "你好\\tniho" matched inside "你好\\tnihoa"
  * "zzuhi" matched inside "党组织\\tdangzzuhi"
so marker/alias counts came out 2 instead of 1.  This script reads the real
post-test state (installed dir + %APPDATA%\\Rime + install-test-m3.json) and
applies exact whole-line matching, mirroring the fixed Get-LineCount logic.
"""
import hashlib
import json
import os
from pathlib import Path

M3 = Path(__file__).resolve().parent.parent
WS = M3.parent
INSTALL = Path(r"E:\IME\WeaselM1")
USER = Path(os.environ["APPDATA"]) / "Rime"
FIX = M3 / "fix"
ALIAS_LINES = ["中国\tzhonggu", "北京\tbeijin", "你好\tniho", "你好\tnihap", "今天天气很好\tjintiantianqihenha"]
M2_MARKER = "今天天气很好\tjintiantianqihenha"
M3_MARKER = "组织\tzzuhi"


def sha(p: Path):
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None


def exact_count(text, line):
    n = 0
    for ln in text.splitlines():
        if ln == line:
            n += 1
    return n


def main():
    test_json = json.load(open(M3 / "logs" / "install-test-m3.json", encoding="utf-8-sig"))
    preset_cp = (INSTALL / "preset" / "rime-ice" / "custom_phrase.txt").read_text(encoding="utf-8")
    preset = {
        "bytes": (INSTALL / "preset" / "rime-ice" / "custom_phrase.txt").stat().st_size,
        "m2_marker": exact_count(preset_cp, M2_MARKER),
        "m3_marker": exact_count(preset_cp, M3_MARKER),
        "alias_counts": [exact_count(preset_cp, l) for l in ALIAS_LINES],
    }
    user_cp_bytes = (USER / "custom_phrase.txt").read_bytes()
    user_cp = user_cp_bytes.decode("utf-8")
    user = {
        "bytes": len(user_cp_bytes),
        "has_bom": user_cp_bytes[:3] == b"\xef\xbb\xbf",
        "m2_marker": exact_count(user_cp, M2_MARKER),
        "m3_marker": exact_count(user_cp, M3_MARKER),
        "alias_counts": [exact_count(user_cp, l) for l in ALIAS_LINES],
        "yaml_sha_ok": sha(USER / "rime_ice.custom.yaml") == sha(FIX / "rime_ice.custom.yaml"),
        "dict_has_en_mixed": "en_mixed" in (USER / "rime_ice.dict.yaml").read_text(encoding="utf-8"),
        "enmixed_sha_ok": sha(USER / "en_mixed.dict.yaml") == sha(FIX / "en_mixed.dict.yaml"),
    }
    expected_cp = 1800 + (FIX / "custom_phrase_m3_add.txt").stat().st_size
    au = test_json.get("after_uninstall", {}).get("user_fix", {})

    checks = {
        "preset_m2_phrase_has_aliases": (preset["m2_marker"] == 1 and preset["alias_counts"] == [1] * len(ALIAS_LINES)),
        "preset_m3_phrase_has_markers": (preset["m2_marker"] == 1 and preset["m3_marker"] == 1),
        "user_phrase_appended_clean": (user["bytes"] == expected_cp and not user["has_bom"] and user["m2_marker"] == 1 and user["m3_marker"] == 1 and user["alias_counts"] == [1] * len(ALIAS_LINES)),
        "reinstall_idempotent": (user["bytes"] == expected_cp and user["m2_marker"] == 1 and user["m3_marker"] == 1 and user["yaml_sha_ok"] and user["dict_has_en_mixed"] and user["enmixed_sha_ok"]),
        "uninstall_keeps_m3_fix": bool(au.get("dict_has_en_mixed") and au.get("enmixed_exists") and au.get("cp_bytes") == expected_cp and au.get("cp_m3_marker_count") == test_json.get("after_install", {}).get("user_fix", {}).get("cp_m3_marker_count")),
    }
    out = {
        "expected_cp_bytes": expected_cp,
        "preset": preset,
        "user": user,
        "after_uninstall_from_test_json": au,
        "checks": checks,
        "all_passed": all(checks.values()),
        "explanation": "Original 5 failures were substring-count false alarms: '你好\\tniho' matches inside '你好\\tnihoa' and 'zzuhi' inside '党组织\\tdangzzuhi'. Exact whole-line matching gives count 1 for every marker/alias; install-test-m3.ps1 has been patched with Get-LineCount for future runs.",
    }
    json.dump(out, open(M3 / "logs" / "verify-state-m3.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({"expected_cp_bytes": expected_cp, "preset": preset, "user": user, "checks": checks, "all_passed": out["all_passed"]}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
