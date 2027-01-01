#!/usr/bin/env python3
"""M3-0b multi-window concurrency probe controller.

Starts two idle WinForms workers (conc_worker.ps1), each with a Weasel TSF
session, then injects key bursts into the foreground window while switching
between the two windows as fast as possible so both TSF threads issue
overlapping ProcessKeyEvent IPC requests to WeaselServer (g_api_mutex).

Usage: conc_controller.py <single|dual> <out_json>
"""
import ctypes
import ctypes.wintypes as wt
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PS = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"),
                  "System32", "WindowsPowerShell", "v1.0", "powershell.exe")
WORKER = os.path.join(HERE, "conc_worker.ps1")
WEASEL_DIR = r"E:\IME\WeaselM1"
LOGDIR = os.path.join(HERE, "..", "logs")

user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

user32.FindWindowW.restype = wt.HWND
user32.FindWindowW.argtypes = [wt.LPCWSTR, wt.LPCWSTR]
user32.GetForegroundWindow.restype = wt.HWND
user32.SetForegroundWindow.restype = wt.BOOL
user32.ShowWindow.restype = wt.BOOL
user32.BringWindowToTop.restype = wt.BOOL
user32.AttachThreadInput.restype = wt.BOOL
user32.GetWindowThreadProcessId.restype = wt.DWORD
user32.GetWindowThreadProcessId.argtypes = [wt.HWND, ctypes.POINTER(wt.DWORD)]
kernel32.GetCurrentThreadId.restype = wt.DWORD


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [("wVk", wt.WORD), ("wScan", wt.WORD), ("dwFlags", wt.DWORD),
                ("time", wt.DWORD), ("dwExtraInfo", ctypes.c_ulonglong)]


class INPUT(ctypes.Structure):
    # x64 INPUT is 40 bytes: type(4) + padding(4) + union(32); the keyboard
    # branch only needs 24 bytes, so pad the tail to 8.
    _fields_ = [("type", wt.DWORD), ("_pad", wt.DWORD), ("ki", KEYBDINPUT),
                ("_tail", ctypes.c_ulonglong)]


user32.SendInput.restype = wt.UINT
user32.SendInput.argtypes = [wt.UINT, ctypes.POINTER(INPUT), ctypes.c_int]
INPUT_SIZE = ctypes.sizeof(INPUT)
assert INPUT_SIZE == 40, INPUT_SIZE


def make_input(vk, flags):
    inp = INPUT()
    inp.type = 1
    inp.ki = KEYBDINPUT(vk, 0, flags, 0, 0)
    return inp


def send_chars(text):
    arr = []
    for ch in text:
        vk = 0x20 if ch == ' ' else ord(ch.upper())
        arr.append(make_input(vk, 0))
        arr.append(make_input(vk, 2))
    buf = (INPUT * len(arr))(*arr)
    n = user32.SendInput(len(arr), buf, INPUT_SIZE)
    return n


def focus(hwnd, timeout_s=1.0):
    user32.ShowWindow(hwnd, 9)
    user32.BringWindowToTop(hwnd)
    user32.SetForegroundWindow(hwnd)
    t0 = time.time()
    while time.time() - t0 < timeout_s:
        if user32.GetForegroundWindow() == hwnd:
            return True
        # attach to current foreground thread and retry
        fg = user32.GetForegroundWindow()
        pid = wt.DWORD()
        fg_tid = user32.GetWindowThreadProcessId(fg, ctypes.byref(pid))
        cur_tid = kernel32.GetCurrentThreadId()
        attached = False
        if fg_tid and fg_tid != cur_tid:
            attached = bool(user32.AttachThreadInput(cur_tid, fg_tid, True))
        user32.SetForegroundWindow(hwnd)
        if attached:
            user32.AttachThreadInput(cur_tid, fg_tid, False)
        if user32.GetForegroundWindow() == hwnd:
            return True
        time.sleep(0.01)
    return user32.GetForegroundWindow() == hwnd


def server_running():
    out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq WeaselServer.exe", "/NH"],
                         stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout
    return b"WeaselServer.exe" in out


def start_worker(title, ready):
    if os.path.exists(ready):
        os.remove(ready)
    return subprocess.Popen(
        [PS, "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-File", WORKER,
         "-Title", title, "-ReadyFile", ready, "-LifetimeSec", "240"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def wait_ready(ready, timeout=30):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if os.path.exists(ready):
            return json.load(open(ready, encoding="utf-8-sig"))
        time.sleep(0.2)
    raise RuntimeError("worker not ready: " + ready)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "single"
    out_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(LOGDIR, "conc-%s.json" % mode)
    dual = (mode == "dual")
    os.makedirs(LOGDIR, exist_ok=True)

    srv = None
    if not server_running():
        srv = subprocess.Popen([os.path.join(WEASEL_DIR, "WeaselServer.exe")], cwd=WEASEL_DIR)
        time.sleep(2.5)

    ready_a = os.path.join(LOGDIR, "_ready_a.json")
    ready_b = os.path.join(LOGDIR, "_ready_b.json")
    title_a = "IME_M3_CONC_A_" + mode
    title_b = "IME_M3_CONC_B_" + mode
    pa = start_worker(title_a, ready_a)
    pb = start_worker(title_b, ready_b) if dual else None
    res = {"mode": mode, "started": time.strftime("%Y-%m-%dT%H:%M:%S"), "errors": []}
    try:
        ra = wait_ready(ready_a)
        rb = wait_ready(ready_b) if dual else None
        res["worker_a"] = ra
        res["worker_b"] = rb
        time.sleep(1.5)  # settle focus / server
        hwnd_a = user32.FindWindowW(None, title_a)
        hwnd_b = user32.FindWindowW(None, title_b) if dual else None
        res["hwnd_a"] = int(hwnd_a or 0)
        res["hwnd_b"] = int(hwnd_b or 0)
        if not hwnd_a:
            raise RuntimeError("window A not found")
        if dual and not hwnd_b:
            raise RuntimeError("window B not found")

        # Burst = 'nihao ' + 'shurufa ' (14 keystrokes, 2 commits)
        burst = "nihao shurufa "
        rounds = 20
        events = []
        t_start = time.time()
        for r in range(rounds):
            ok_a = focus(hwnd_a)
            n_a = send_chars(burst)
            events.append({"r": r, "t": round(time.time() - t_start, 3), "win": "A", "focus": ok_a, "sent": n_a})
            if dual:
                ok_b = focus(hwnd_b)
                n_b = send_chars(burst)
                events.append({"r": r, "t": round(time.time() - t_start, 3), "win": "B", "focus": ok_b, "sent": n_b})
            time.sleep(0.03)
        t_inject = time.time() - t_start
        time.sleep(4.0)  # drain
        res["rounds"] = rounds
        res["burst"] = burst
        res["inject_seconds"] = round(t_inject, 3)
        res["keys_sent"] = sum(e["sent"] for e in events)
        res["focus_fail"] = sum(1 for e in events if not e["focus"])
        res["events"] = events
    except Exception as exc:
        res["errors"].append(str(exc))
    finally:
        for p in (pa, pb):
            if p is not None:
                try:
                    p.terminate()
                except Exception:
                    pass
        if srv is not None:
            try:
                srv.terminate()
            except Exception:
                pass
        time.sleep(0.5)
    res["finished"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)
    print(json.dumps({k: res.get(k) for k in ("mode", "rounds", "keys_sent", "focus_fail", "inject_seconds", "errors")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
