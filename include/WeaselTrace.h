// Lightweight latency trace for Weasel (M0 ETW instrumentation).
//
// Two sinks, both driven by the same call sites:
//   1. ETW (Event Tracing for Windows) provider "RimeWeaselTrace"
//      GUID {6f9a7e51-3c2b-4f0a-9d61-8a2c5b7e4d13}, TraceLogging self-describing
//      events named "WeaselSpan" (Level=Informational, Keyword=0x1).
//   2. A per-process TSV file under %TEMP%\weaseltrace\<exe>-<pid>.tsv so the same
//      spans can be collected without an elevated ETW session.
//
// Tracing is opt-in per process and is resolved once at first use:
//   - environment variable WEASEL_TRACE=1, or
//   - HKCU\Software\Rime\weasel : TraceEnabled (REG_SZ "1" or "yes")
//
// The duration of a span is computed with QueryPerformanceCounter *before*
// Emit() is called, so the trace write is not part of the reported span.
//
// Include this header for declarations. Define WEASEL_TRACE_IMPL in exactly one
// translation unit per binary before including it (see WeaselTSF/WeaselTSF.cpp
// and RimeWithWeasel/RimeWithWeasel.cpp) to instantiate the provider and sink.

#pragma once
#include <windows.h>
#include <stdint.h>

namespace weasel {
namespace trace {

// Event names and their payload fields (a, b, c):
//   tsf_ensure : a = ensure ok (0/1)
//   tsf_ipc    : a = keycode, b = modifier mask, c = eaten (0/1)
//   tsf_edit   : a = async (0/1)   [RequestEditSession in _UpdateComposition]
//   tsf_doedit : a = commit length, b = status.composing (0/1), c = ok (0/1)
//   tsf_keytotal: a = vkey, b = eaten (0/1)   [_ProcessKeyEvent, whole body]
//   tsf_cb     : a = phase (1=TestKeyDown 2=KeyDown 3=TestKeyUp 4=KeyUp),
//                b = vkey, c = eaten (0/1)
//   srv_wait   : a = ipc message, b = 0        [waiting for g_api_mutex]
//   srv_req    : a = ipc message, b = 0        [HandlePipeMessage + response]
//   srv_rime   : a = keycode, b = mask, c = handled (0/1)
//   srv_resp   : a = 0, b = 0                  [_Respond: build + send response]
//   srv_ui     : a = 0, b = 0                  [_UpdateUI: candidate panel + tray]

inline long long QpcFreq() {
  static const long long f = []() {
    LARGE_INTEGER x;
    QueryPerformanceFrequency(&x);
    return x.QuadPart ? x.QuadPart : 1;
  }();
  return f;
}

inline long long QpcNow() {
  LARGE_INTEGER x;
  QueryPerformanceCounter(&x);
  return x.QuadPart;
}

inline unsigned long long UsBetween(long long t0, long long t1) {
  long long d = t1 - t0;
  if (d < 0)
    d = 0;
  return static_cast<unsigned long long>((d * 1000000LL) /
                                         QpcFreq());
}

bool Enabled();
void Emit(const char* ev,
          unsigned long long dur_us,
          uint32_t a,
          uint32_t b,
          unsigned long long c);

// Small RAII helper: emits the span with a=keycode, b=eaten at scope exit.
struct Span {
  const char* ev;
  long long t0;
  uint32_t a;
  uint32_t b;
  unsigned long long c;
  Span(const char* e, uint32_t aa = 0, uint32_t bb = 0, unsigned long long cc = 0)
      : ev(e), t0(QpcNow()), a(aa), b(bb), c(cc) {}
  ~Span() {
    if (Enabled())
      Emit(ev, UsBetween(t0, QpcNow()), a, b, c);
  }
  void set(uint32_t aa, uint32_t bb, unsigned long long cc = 0) {
    a = aa;
    b = bb;
    c = cc;
  }
};

}  // namespace trace
}  // namespace weasel

#ifdef WEASEL_TRACE_IMPL

#include <TraceLoggingProvider.h>
#include <cstdio>
#include <cstring>
#include <mutex>
#include <string>

TRACELOGGING_DEFINE_PROVIDER(
    g_weaselTraceProvider,
    "RimeWeaselTrace",
    // {6f9a7e51-3c2b-4f0a-9d61-8a2c5b7e4d13}
    (0x6f9a7e51, 0x3c2b, 0x4f0a, 0x9d, 0x61, 0x8a, 0x2c, 0x5b, 0x7e, 0x4d, 0x13));

#pragma comment(lib, "advapi32.lib")

namespace weasel {
namespace trace {
namespace {

struct Sink {
  bool enabled = false;
  bool registered = false;
  HANDLE hFile = INVALID_HANDLE_VALUE;
  std::mutex mtx;

  Sink() {
    wchar_t buf[16] = {0};
    DWORD n = GetEnvironmentVariableW(L"WEASEL_TRACE", buf, 16);
    if (n > 0 && n < 16 && buf[0] == L'1')
      enabled = true;
    if (!enabled) {
      HKEY k = NULL;
      if (RegOpenKeyExW(HKEY_CURRENT_USER, L"Software\\Rime\\weasel", 0,
                        KEY_QUERY_VALUE, &k) == ERROR_SUCCESS) {
        wchar_t v[16] = {0};
        DWORD sz = sizeof(v);
        DWORD type = 0;
        if (RegQueryValueExW(k, L"TraceEnabled", 0, &type, (LPBYTE)v, &sz) ==
                ERROR_SUCCESS &&
            type == REG_SZ) {
          if (v[0] == L'1' || v[0] == L'y' || v[0] == L'Y')
            enabled = true;
        }
        RegCloseKey(k);
      }
    }
    if (!enabled)
      return;

    TraceLoggingRegister(g_weaselTraceProvider);
    registered = true;

    wchar_t tmp[MAX_PATH] = {0};
    DWORD tl = GetTempPathW(MAX_PATH, tmp);
    if (tl == 0 || tl >= MAX_PATH)
      return;
    std::wstring dir(tmp, tl);
    dir += L"weaseltrace";
    CreateDirectoryW(dir.c_str(), NULL);

    wchar_t exe[MAX_PATH] = {0};
    GetModuleFileNameW(NULL, exe, MAX_PATH);
    std::wstring name(exe);
    size_t p = name.find_last_of(L"\\/");
    if (p != std::wstring::npos)
      name = name.substr(p + 1);
    for (auto& ch : name) {
      if (!((ch >= L'a' && ch <= L'z') || (ch >= L'A' && ch <= L'Z') ||
            (ch >= L'0' && ch <= L'9') || ch == L'-' || ch == L'_'))
        ch = L'_';
    }
    wchar_t path[MAX_PATH] = {0};
    _snwprintf_s(path, _countof(path), _TRUNCATE, L"%s\\%s-%lu.tsv",
                 dir.c_str(), name.c_str(), GetCurrentProcessId());
    hFile = CreateFileW(path, FILE_APPEND_DATA,
                        FILE_SHARE_READ | FILE_SHARE_WRITE, NULL, OPEN_ALWAYS,
                        FILE_ATTRIBUTE_NORMAL, NULL);
  }

  ~Sink() {
    if (hFile != INVALID_HANDLE_VALUE)
      CloseHandle(hFile);
    if (registered)
      TraceLoggingUnregister(g_weaselTraceProvider);
  }
};

Sink& GetSink() {
  static Sink s;
  return s;
}

}  // namespace

bool Enabled() {
  return GetSink().enabled;
}

void Emit(const char* ev,
          unsigned long long dur_us,
          uint32_t a,
          uint32_t b,
          unsigned long long c) {
  Sink& s = GetSink();
  if (!s.enabled)
    return;

  FILETIME ft;
  GetSystemTimePreciseAsFileTime(&ft);
  ULARGE_INTEGER ui;
  ui.LowPart = ft.dwLowDateTime;
  ui.HighPart = ft.dwHighDateTime;
  const uint32_t pid = static_cast<uint32_t>(GetCurrentProcessId());
  const uint32_t tid = static_cast<uint32_t>(GetCurrentThreadId());

  TraceLoggingWrite(g_weaselTraceProvider, "WeaselSpan",
                    // 4 == WINEVENT_LEVEL_INFO (winmeta.h is not included here)
                    TraceLoggingLevel(4),
                    TraceLoggingKeyword(0x1), TraceLoggingString(ev, "ev"),
                    TraceLoggingUInt64(dur_us, "dur_us"),
                    TraceLoggingUInt32(a, "a"), TraceLoggingUInt32(b, "b"),
                    TraceLoggingUInt64(c, "c"), TraceLoggingUInt32(pid, "pid"),
                    TraceLoggingUInt32(tid, "tid"),
                    TraceLoggingUInt64(ui.QuadPart, "ts"));

  if (s.hFile == INVALID_HANDLE_VALUE)
    return;
  char line[256];
  int len = _snprintf_s(line, sizeof(line), _TRUNCATE,
                        "%llu\t%lu\t%lu\t%s\t%llu\t%u\t%u\t%llu\n",
                        static_cast<unsigned long long>(ui.QuadPart),
                        static_cast<unsigned long>(pid),
                        static_cast<unsigned long>(tid), ev, dur_us, a, b, c);
  if (len > 0) {
    std::lock_guard<std::mutex> lock(s.mtx);
    DWORD written = 0;
    WriteFile(s.hFile, line, static_cast<DWORD>(len), &written, NULL);
  }
}

}  // namespace trace
}  // namespace weasel

#endif  // WEASEL_TRACE_IMPL
