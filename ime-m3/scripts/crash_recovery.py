#!/usr/bin/env python3
"""M3-2 crash recovery: force-kill WeaselServer, verify TSF auto-restarts it and typing still works."""
import json
import os
import subprocess
import time

HERE = os.path.dirname(os.path.abspath(__file__))
M3 = os.path.dirname(HERE)
WEASEL_DIR = r"E:\IME\WeaselM1"
OUT = os.path.join(M3, "logs", "crash-recovery-m3.json")


def server_pids():
    out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq WeaselServer.exe", "/FO", "CSV", "/NH"],
                         stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout
    pids = []
    for line in out.decode("mbcs", "replace").splitlines():
        if "WeaselServer" in line:
            parts = [p.strip('"') for p in line.split('","')]
            if len(parts) >= 2 and parts[1].isdigit():
                pids.append(int(parts[1]))
    return pids


def main():
    res = {"ts": time.strftime("%Y-%m-%d %H:%M:%S")}
    if not server_pids():
        subprocess.Popen([os.path.join(WEASEL_DIR, "WeaselServer.exe")], cwd=WEASEL_DIR)
        time.sleep(2.5)
    before = server_pids()
    res["pid_before"] = before
    assert before, "server not running before crash test"
    t0 = time.time()
    subprocess.run(["taskkill", "/F", "/PID", str(before[0])], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    time.sleep(0.5)
    res["pids_after_kill"] = server_pids()
    res["kill_verified"] = (len(res["pids_after_kill"]) == 0)
    # run the live probe: TSF should auto-start the server on the first key
    env = dict(os.environ)
    p = subprocess.run([os.path.join(M3, "..", "ime-m2", ".venv", "Scripts", "python.exe"),
                        os.path.join(HERE, "run_live_probe_m3.py")],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=240)
    res["probe_exit"] = p.returncode
    res["probe_stdout_tail"] = p.stdout.decode("utf-8", "replace")[-1600:]
    res["elapsed_s"] = round(time.time() - t0, 1)
    try:
        pj = json.load(open(os.path.join(M3, "logs", "live-rule-fix-probe-m3.json"), encoding="utf-8-sig"))
        res["probe_passed"] = pj.get("passed")
        res["probe_total"] = pj.get("total")
        res["probe_ts"] = pj.get("ts")
    except Exception as exc:
        res["probe_parse_error"] = str(exc)
    res["pids_after_probe"] = server_pids()
    res["auto_restart"] = len(res["pids_after_probe"]) > 0
    json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
