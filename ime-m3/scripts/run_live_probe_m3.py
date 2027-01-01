#!/usr/bin/env python3
"""Run the M3 live typing probe under Windows PowerShell STA and print JSON."""
import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
PROBE = os.path.join(HERE, "live_rule_probe_m3.ps1")
OUT = os.path.join(HERE, "..", "logs", "live-rule-fix-probe-m3.json")
SHELL = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"),
                     "System32", "WindowsPowerShell", "v1.0", "powershell.exe")

r = subprocess.run([SHELL, "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass",
                    "-File", PROBE, "-OutFile", OUT], timeout=240)
print("exit", r.returncode)
if os.path.exists(OUT):
    d = json.load(open(OUT, encoding="utf-8-sig"))
    print("passed", d.get("passed"), "/", d.get("total"), "panel_seen", d.get("panel_seen"), "error", d.get("error"))
    for x in d.get("results", []):
        print(("PASS" if x["ok"] else "FAIL"), x["id"], x["keys"], "->", x["got"], "expect", x["expect"])
