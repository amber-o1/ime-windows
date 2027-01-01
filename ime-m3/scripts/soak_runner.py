#!/usr/bin/env python3
"""M3-2 soak runner: drive continuous typing workload and sample WeaselServer.

Starts WeaselServer itself (so the PID is known), runs ime_workload.ps1 for
the given rounds while sampling memory/handles/CPU of the server process and
the rime_ice.userdb size every SampleSec seconds.

Usage: soak_runner.py [rounds] [interval_ms] [sample_sec] [out_json]
"""
import ctypes
import ctypes.wintypes as wt
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
M3 = os.path.dirname(HERE)
WEASEL_DIR = r"E:\IME\WeaselM1"
PSScript = os.path.join(M3, "..", "ime-m0", "scripts", "ime_workload.ps1")
SHELL = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"),
                     "System32", "WindowsPowerShell", "v1.0", "powershell.exe")
USERDB = os.path.join(os.environ.get("APPDATA", ""), "Rime", "rime_ice.userdb")

kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
psapi = ctypes.WinDLL("psapi", use_last_error=True)


class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
    _fields_ = [("cb", wt.DWORD), ("PageFaultCount", wt.DWORD),
                ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t)]


psapi.GetProcessMemoryInfo.argtypes = [wt.HANDLE, ctypes.POINTER(PROCESS_MEMORY_COUNTERS), wt.DWORD]
psapi.GetProcessMemoryInfo.restype = wt.BOOL
kernel32.OpenProcess.restype = wt.HANDLE
kernel32.OpenProcess.argtypes = [wt.DWORD, wt.BOOL, wt.DWORD]
kernel32.GetProcessHandleCount.argtypes = [wt.HANDLE, ctypes.POINTER(wt.DWORD)]
kernel32.GetProcessHandleCount.restype = wt.BOOL
kernel32.GetProcessTimes.argtypes = [wt.HANDLE] + [ctypes.POINTER(ctypes.c_ulonglong)] * 4
kernel32.GetProcessTimes.restype = wt.BOOL
kernel32.CloseHandle.argtypes = [wt.HANDLE]


def proc_stats(pid):
    h = kernel32.OpenProcess(0x0400 | 0x0010, False, pid)  # QUERY_INFO | VM_READ
    if not h:
        return None
    try:
        mc = PROCESS_MEMORY_COUNTERS()
        mc.cb = ctypes.sizeof(mc)
        if not psapi.GetProcessMemoryInfo(h, ctypes.byref(mc), mc.cb):
            return None
        handles = wt.DWORD()
        kernel32.GetProcessHandleCount(h, ctypes.byref(handles))
        c, e, k, u = (ctypes.c_ulonglong() for _ in range(4))
        kernel32.GetProcessTimes(h, ctypes.byref(c), ctypes.byref(e), ctypes.byref(k), ctypes.byref(u))
        cpu_s = (k.value + u.value) / 1e7
        return {
            "ws_mb": round(mc.WorkingSetSize / 1048576.0, 1),
            "private_mb": round(mc.PagefileUsage / 1048576.0, 1),
            "peak_ws_mb": round(mc.PeakWorkingSetSize / 1048576.0, 1),
            "handles": int(handles.value),
            "cpu_s": round(cpu_s, 2),
            "page_faults": int(mc.PageFaultCount),
        }
    finally:
        kernel32.CloseHandle(h)


def userdb_stats():
    total = 0
    count = 0
    if os.path.isdir(USERDB):
        for root, _, files in os.walk(USERDB):
            for f in files:
                try:
                    total += os.path.getsize(os.path.join(root, f))
                    count += 1
                except OSError:
                    pass
    return {"bytes": total, "files": count}


def server_running():
    out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq WeaselServer.exe", "/NH"],
                         stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout
    return b"WeaselServer.exe" in out


def main():
    rounds = int(sys.argv[1]) if len(sys.argv) > 1 else 34
    interval = int(sys.argv[2]) if len(sys.argv) > 2 else 70
    sample_sec = int(sys.argv[3]) if len(sys.argv) > 3 else 15
    out_path = sys.argv[4] if len(sys.argv) > 4 else os.path.join(M3, "logs", "soak-m3.json")
    meta_path = os.path.join(M3, "logs", "soak-m3-workload-meta.json")
    os.makedirs(os.path.dirname(meta_path), exist_ok=True)

    # ensure no stray server, then start one so we know the PID
    if server_running():
        subprocess.run([os.path.join(WEASEL_DIR, "WeaselServer.exe"), "/q"])
        time.sleep(1.5)
    srv = subprocess.Popen([os.path.join(WEASEL_DIR, "WeaselServer.exe")], cwd=WEASEL_DIR)
    time.sleep(2.5)
    pid = srv.pid
    samples = []
    t0 = time.time()

    def snap(tag):
        st = proc_stats(pid)
        ud = userdb_stats()
        if st is not None:
            st.update({"t": round(time.time() - t0, 1), "tag": tag, "userdb_bytes": ud["bytes"]})
            samples.append(st)

    snap("baseline")
    wl = subprocess.Popen(
        [SHELL, "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-File", PSScript,
         "-Rounds", str(rounds), "-IntervalMs", str(interval), "-OutMeta", meta_path],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    while wl.poll() is None:
        time.sleep(sample_sec)
        snap("run")
    wl_out = wl.stdout.read().decode("utf-8", "replace") if wl.stdout else ""
    time.sleep(2)
    snap("final")
    meta = {}
    if os.path.exists(meta_path):
        try:
            meta = json.load(open(meta_path, encoding="utf-8-sig"))
        except Exception:
            pass
    alive = srv.poll() is None
    try:
        srv.terminate()
    except Exception:
        pass

    res = {
        "rounds": rounds, "interval_ms": interval, "expected_keys": 167 * rounds,
        "workload_exit": wl.returncode, "workload_meta": meta,
        "server_pid": pid, "server_alive_at_end": alive,
        "samples": samples,
    }
    json.dump(res, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    def rng(key):
        vals = [s[key] for s in samples]
        return min(vals), max(vals), vals[-1]
    print("samples:", len(samples), "exit:", wl.returncode, "alive:", alive)
    if samples:
        for key in ("ws_mb", "private_mb", "handles", "cpu_s", "page_faults", "userdb_bytes"):
            if all(key in s for s in samples):
                mn, mx, last = rng(key)
                print("  %-12s min=%s max=%s last=%s" % (key, mn, mx, last))
    print("meta:", json.dumps(meta, ensure_ascii=False)[:300])


if __name__ == "__main__":
    main()
