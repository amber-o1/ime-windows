#!/usr/bin/env python3
"""Run a PowerShell script under Windows PowerShell STA and print exit code.

Usage: run_ps_sta.py <script.ps1> [args...]
"""
import os
import subprocess
import sys

SHELL = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"),
                     "System32", "WindowsPowerShell", "v1.0", "powershell.exe")


def main():
    ps1 = sys.argv[1]
    args = sys.argv[2:]
    r = subprocess.run(
        [SHELL, "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-File", ps1] + args,
        timeout=300)
    print("exit", r.returncode)
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
