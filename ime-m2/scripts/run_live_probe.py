#!/usr/bin/env python3
"""Launch the live rule-fix probe (Windows PowerShell, STA) and print its JSON."""
import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
PROBE = os.path.join(HERE, "live_rule_probe.ps1")
OUT = os.path.join(HERE, "..", "logs", "live-rule-fix-probe.json")
SHELL = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"),
                     "System32", "WindowsPowerShell", "v1.0", "powershell.exe")

r = subprocess.run(
    [SHELL, "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass",
     "-File", PROBE, "-OutFile", OUT],
    timeout=120)
print("exit", r.returncode)
if os.path.exists(OUT):
    print(json.dumps(json.load(open(OUT, encoding="utf-8-sig")),
                     ensure_ascii=False, indent=1))
else:
    print("no output file")
