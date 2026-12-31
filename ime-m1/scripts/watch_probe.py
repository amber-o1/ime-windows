#!/usr/bin/env python3
"""Run pw_edit_probe.ps1 while sampling rime_ice.userdb file sizes every 50 ms."""
import json
import os
import subprocess
import sys
import time

PROBE = r"E:\WorkBuddyData\2026-12-31-10-48-41\ime-m1\scripts\pw_edit_probe.ps1"
OUT = r"E:\WorkBuddyData\2026-12-31-10-48-41\ime-m1\logs\watch-probe.json"
UD = os.path.join(os.environ["APPDATA"], "Rime", "rime_ice.userdb")


def snap():
    d = {}
    try:
        for f in os.listdir(UD):
            p = os.path.join(UD, f)
            try:
                st = os.stat(p)
                d[f] = st.st_size
            except OSError:
                pass
    except OSError:
        pass
    return d


def main():
    proc = subprocess.Popen(
        ["powershell.exe", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass",
         "-File", PROBE, "-OutFile", OUT],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    samples = []
    prev = snap()
    t0 = time.time()
    while proc.poll() is None:
        cur = snap()
        if cur != prev:
            samples.append({"t": round(time.time() - t0, 2), "state": cur})
            prev = cur
        time.sleep(0.05)
    out = proc.stdout.read().decode("utf-8", "replace")
    rec = json.load(open(OUT, encoding="utf-8"))
    W = rec.get("windows", {})
    # convert probe FILETIME markers to epoch-ish seconds relative to run start
    marks = {}
    try:
        import datetime
        epoch = datetime.datetime(1601, 1, 1)
        for k, v in W.items():
            dt = epoch + datetime.timedelta(microseconds=int(v) / 10)
            marks[k] = round((dt - datetime.datetime.utcnow()).total_seconds() + (time.time() - t0), 2)
    except Exception as e:
        marks["error"] = str(e)
    print(json.dumps({"returncode": proc.returncode, "out": out[-500:],
                      "userdb_changes": samples, "probe_markers": marks,
                      "pw_cand": rec.get("pw_cand_seen"),
                      "pw_final": rec.get("pw_final"),
                      "normal_final": rec.get("normal_final"),
                      "userdb_before_pw": rec.get("userdb_before_pw"),
                      "userdb_after_pw": rec.get("userdb_after_pw")},
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
