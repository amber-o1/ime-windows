#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate M4 live probe (M3 26 cases + 2 M4 typo aliases) from the verified M3 probe script."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
M3 = HERE.parent.parent / "ime-m3" / "scripts"
src = (M3 / "live_rule_probe_m3.ps1").read_text(encoding="utf-8-sig")
anchor = "  @{ id = 'ctl-nihao';      keys = 'nihao ';                      expect = '你好' }\n)"
assert anchor in src
new_cases = ("  @{ id = 'ctl-nihao';      keys = 'nihao ';                      expect = '你好' },\n"
             "  @{ id = 'm4-znogguo';     keys = 'znogguo ';                    expect = '中国' },\n"
             "  @{ id = 'm4-mingtianjia'; keys = 'mingtianjia ';                expect = '明天见' }\n)")
src = src.replace(anchor, new_cases, 1)
out = HERE / "live_rule_probe_m4.ps1"
out.write_text(src, encoding="utf-8-sig", newline="\r\n")
print("written", out, "cases:", src.count("id = '"))
