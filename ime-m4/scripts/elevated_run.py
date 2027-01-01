#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Trigger the elevated runner task and wait for completion.

Prereq: user ran E:\\IME\\setup_elevated_task.cmd once as Administrator (creates scheduled task
"ime-elevated-runner").

Usage:
  elevated_run.py --whoami                 # quick elevation check
  elevated_run.py --cmd-file FILE          # run a .cmd/.ps1 file via the runner
  elevated_run.py --command "..."          # run arbitrary cmd line (written into job.cmd)
  elevated_run.py --install-test m3        # convenience: run ime-m3 install_test_m3.ps1 elevated
"""
import argparse
import os
import subprocess
import sys
import time

RUNNER_DIR = r"E:\IME\elevated-runner"
TASK = "ime-elevated-runner"


def run_job(job_text, timeout=1800, poll=0.5, quiet=False):
    job = os.path.join(RUNNER_DIR, "job.cmd")
    done = os.path.join(RUNNER_DIR, "job.done")
    log = os.path.join(RUNNER_DIR, "job.log")
    if not os.path.isdir(RUNNER_DIR):
        raise SystemExit("runner dir missing: %s (run E:\\IME\\setup_elevated_task.cmd as admin once)" % RUNNER_DIR)
    with open(job, "w", encoding="ascii", newline="\r\n") as f:
        f.write(job_text.replace("\r\n", "\n").replace("\n", "\r\n") + "\r\n")
    if os.path.exists(done):
        os.remove(done)
    r = subprocess.run(["schtasks", "/run", "/tn", TASK], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if r.returncode != 0:
        raise SystemExit("schtasks /run failed: %s" % r.stdout.strip())
    t0 = time.time()
    while time.time() - t0 < timeout:
        if os.path.exists(done):
            time.sleep(0.3)  # let log flush
            rc = open(done, encoding="ascii", errors="replace").read().strip()
            text = open(log, encoding="utf-8", errors="replace").read() if os.path.exists(log) else ""
            return int(rc or 0), text, time.time() - t0
        time.sleep(poll)
    raise SystemExit("timeout waiting for elevated job after %ss (task may not be registered)" % timeout)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--whoami", action="store_true")
    ap.add_argument("--cmd-file")
    ap.add_argument("--command")
    ap.add_argument("--install-test", choices=["m2", "m3"])
    ap.add_argument("--timeout", type=int, default=1800)
    args = ap.parse_args()

    if args.whoami:
        job = '@echo off\r\necho whoami: %USERNAME%\r\nnet session >nul 2>&1\r\nif %ERRORLEVEL%==0 (echo elevated: yes) else (echo elevated: no)\r\nwhoami /groups | findstr /C:"S-1-16-12288" >nul && echo integrity: high || echo integrity: not-high\r\n'
    elif args.cmd_file:
        job = '@echo off\r\ncall "%s"\r\nexit /b %%ERRORLEVEL%%\r\n' % args.cmd_file
    elif args.command:
        job = '@echo off\r\n' + args.command + '\r\nexit /b %ERRORLEVEL%\r\n'
    elif args.install_test:
        ps = r'E:\WorkBuddyData\2026-12-31-10-48-41\ime-%s\scripts\install_test_%s.ps1' % (args.install_test, args.install_test)
        job = '@echo off\r\npowershell.exe -NoProfile -ExecutionPolicy Bypass -File "%s"\r\nexit /b %%ERRORLEVEL%%\r\n' % ps
    else:
        ap.error("one of --whoami/--cmd-file/--command/--install-test is required")

    rc, text, el = run_job(job, timeout=args.timeout)
    print("exit=%d elapsed=%.1fs" % (rc, el))
    sys.stdout.write(text)
    sys.exit(rc)


if __name__ == "__main__":
    main()
