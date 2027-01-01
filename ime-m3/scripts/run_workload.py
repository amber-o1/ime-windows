#!/usr/bin/env python3
"""Run ime_workload.ps1 (M0 latency workload) under Windows PowerShell STA.

Usage: run_workload.py <rounds> <interval_ms> <out_meta_json> [script_path]
"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_PS1 = os.path.join(HERE, "..", "..", "ime-m0", "scripts", "ime_workload.ps1")
SHELL = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"),
                     "System32", "WindowsPowerShell", "v1.0", "powershell.exe")
WEASEL_DIR = r"E:\IME\WeaselM1"


def server_running():
    out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq WeaselServer.exe", "/NH"],
                         stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout
    return b"WeaselServer.exe" in out


def main():
    rounds = sys.argv[1] if len(sys.argv) > 1 else "10"
    interval = sys.argv[2] if len(sys.argv) > 2 else "70"
    out_meta = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "..", "logs", "workload-meta.json")
    ps1 = os.path.abspath(sys.argv[4]) if len(sys.argv) > 4 else os.path.abspath(DEFAULT_PS1)
    out_meta = os.path.abspath(out_meta)
    os.makedirs(os.path.dirname(out_meta), exist_ok=True)
    # Pre-start WeaselServer so the TSF probe does not race the server cold start
    # (the trace-enabled server also resolves TraceEnabled at first use).
    srv = None
    if not server_running():
        srv = subprocess.Popen([os.path.join(WEASEL_DIR, "WeaselServer.exe")], cwd=WEASEL_DIR)
        time.sleep(2.5)
    r = subprocess.run(
        [SHELL, "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass",
         "-File", ps1, "-Rounds", str(rounds), "-IntervalMs", str(interval),
         "-OutMeta", out_meta],
        timeout=600)
    print("exit", r.returncode)
    if os.path.exists(out_meta):
        print(open(out_meta, encoding="utf-8-sig").read())
    if srv is not None:
        try:
            srv.terminate()
        except Exception:
            pass


if __name__ == "__main__":
    main()
