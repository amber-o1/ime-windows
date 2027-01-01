# M3-2 稳定性与崩溃恢复（2027-01-01）

- 环境：小狼毫 `0.18.0.0-m2`（`E:\IME\WeaselM1`）+ M3 规则/生成修复已应用到 `%APPDATA%\Rime`（含 59k 行 `custom_phrase.txt`、`en_mixed` 词典导入）。
- 脚本：`scripts/soak_runner.py`（自起 WeaselServer 并采样）、`scripts/crash_recovery.py`。
- 证据：`logs/soak-m3.json`、`logs/soak-m3-workload-meta.json`、`logs/crash-recovery-m3.json`、`logs/live-rule-fix-probe-m3.json`。

## 1. 连续输入 soak

- 负载：`ime-m0/scripts/ime_workload.ps1` 34 轮 × 10 词（`Rounds=34, IntervalMs=70`），共 **5,678 键 / 340 次空格上屏**，持续 **452 s（约 7.5 分钟）**；`workload exit=0`、`error=null`、全程 `WeaselServer` 存活无崩溃/重启。
- 采样：每 15 s 一次，共 32 个采样（含 baseline / final）。

| 指标 | 基线 | 运行期最小–最大 | 结束值 | 判定 |
|---|---|---|---|---|
| 工作集 WorkingSet | 27.4 MB | 49.0 – 50.2 MB（稳态平台） | 34.1 MB（空闲回落） | 运行期**无单调增长**（45 s 后稳定在 49–50 MB）；远低于 120 MB 增量上限参考 |
| 私有字节 Private | 58.7 MB | 70.1 – 70.9 MB | 62.8 MB | 稳态平台无明显泄漏 |
| 句柄数 Handles | 279 | 308 – 312 | 287 | 启动后持平并回落（308→287），**无句柄泄漏** |
| CPU 时间（累计） | 0.28 s | 2.22 → 15.69 s | 15.69 s | 7.5 分钟累计 15.4 s ≈ 单核 3.4% |
| 缺页 PageFaults | 20,247 | 25,000+ | 26,954 | 平稳 |
| `rime_ice.userdb` 体积 | 14,702 B | 13,480 → 41,766 B | 41,766 B | 线性增长（每上屏新词/调频写入，LevelDB 保留历史），属预期；无异常膨胀 |

- 备注：原计划 30 分钟 soak，因测试需以 `SendInput` 占用前台窗口（期间无法正常使用桌面键鼠），本轮压缩为 **7.5 分钟 / 5,678 键**（已超过 M0 单轮 1,670 键的 3.4 倍，内存/句柄趋势已呈平台）；如需 30 分钟版本可在空闲时执行
  `ime-m2/.venv/Scripts/python.exe ime-m3/scripts/soak_runner.py 130 70 30 logs/soak-m3-30min.json`（约 26 分钟，预计 21,710 键）。
- 另：soak 中前 45 s 基线 27.4 MB → 49 MB 的跳升来自首次加载 rime-ice 词典/表 + 59k 短语表（stabledb 读入）与 userdb，属一次性冷启动开销。

## 2. 崩溃恢复（强杀服务）

- 方法：`crash_recovery.py` → 确认服务运行（PID 19328）→ `taskkill /F /PID 19328` → 确认无 WeaselServer 进程 → 立即运行完整实机探针 `run_live_probe_m3.py`（26 项，Windows PowerShell STA 注入 TSF 输入）→ 检查自动拉起与全量通过。
- 结果（`logs/crash-recovery-m3.json`）：
  - `kill_verified=true`（强杀后进程列表为空）；
  - 探针 **26/26 通过**（`probe_exit=0`，`probe_passed=26`，`probe_total=26`），涵盖 M2 回归、M3 缩写/错拼/句内英文/技术词与中文对照；
  - 第一键即触发 TSF 自动拉起新服务：`pids_after_probe=[13356]`（原 19328），`auto_restart=true`；
  - 强杀→探针全部结束耗时 **36.7 s**（含 26 用例逐个键入与提交），无丢键、无错误记录。
- 结论：WeaselServer 崩溃/被结束后，打字时 TSF（`WeaselTSF.cpp` ShellExecute `start_service.bat`）自动拉起并恢复全部功能；用户词库（userdb）在强杀后未损坏（探针提交正常）。
