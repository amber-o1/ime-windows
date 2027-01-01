#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Normalize encodings: add UTF-8 BOM to .ps1 files, convert .cmd to ASCII CRLF, copy to E:/IME."""
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
M4 = HERE.parent
files_ps1 = [HERE / "setup_elevated_task.ps1"]
for p in files_ps1:
    b = p.read_bytes()
    if not b.startswith(b"\xef\xbb\xbf"):
        p.write_bytes(b"\xef\xbb\xbf" + b)
    print("BOM ok", p)

for p in [HERE / "setup_elevated_task.cmd"]:
    t = p.read_text(encoding="utf-8-sig").replace("\r\n", "\n").replace("\n", "\r\n")
    p.write_bytes(t.encode("ascii"))
    print("CRLF ascii ok", p, p.stat().st_size)

dst = Path(r"E:\IME\setup_elevated_task.cmd")
shutil.copyfile(HERE / "setup_elevated_task.cmd", dst)
print("copied", dst, dst.stat().st_size)
