# M3-0 基线复测：配置修复后的延迟与多窗口并发（2027-01-01）

- 环境：Windows 11 26200，i7-13650HX（14C/20T），32 GB；小狼毫 `0.18.0.0-m2`（安装目录 `E:\IME\WeaselM1`）；`%APPDATA%\Rime` 已应用 M2 配置修复（`switches/@3/reset: 0`、`translator/max_sentences: 3`、5 条 `custom_phrase` 别名）。
- 方法：沿用 M0 测量协议与脚本（`ime-m0/scripts/ime_workload.ps1`：10 轮 × 10 词 = 1670 键 + 100 次空格上屏，间隔 70 ms；`analyze_trace.py` 统计），开启 `HKCU\Software\Rime\weasel\TraceEnabled=1` 后重启服务采集，测完已置回 `0`。执行器 `ime-m3/scripts/run_workload.py`（预先拉起 trace-enabled 服务，避免冷启动探测竞态）。
- 证据：`ime-m3/logs/trace-m3-0a/`（第 1 轮）、`logs/trace-m3-0a-r2/`（第 2 轮）、`logs/workload-meta-r1.json`、`logs/workload-meta-r2.json`；统计 `reports/latency-stats-m3-0a{,-r2}.{json,md}`。

## 1. 主链路延迟（M0 基线 vs M2 配置，单位 ms）

| 指标 | M0 基线（10 轮，n=1572/100） | M3-0a 第 1 轮 | M3-0a 第 2 轮 | 变化（对 M0 p95） |
|---|---|---|---|---|
| 键→候选更新 `compose_e2e_cb` p50 / p95 / p99 / max | 4.33 / **21.35** / 25.66 / 65.24 | 3.38 / **12.61** / 14.66 / 44.45 | 3.38 / **12.86** / 14.33 / 44.99 | **−41%**（p95），p50 −22% |
| 键→上屏 `commit_e2e_cb` p50 / p95 / p99 / max | 7.91 / **10.91** / 12.34 / 14.25 | 4.60 / **6.15** / 6.52 / 6.98 | 4.57 / **6.18** / 6.52 / 7.00 | **−43%**（p95） |
| TSF 键按下 IPC `ipc_keydown_eaten` p50 / p95 | 1.37 / 2.59 | 1.44 / 3.00 | 1.45 / 2.75 | +0.4 ms 内（噪声级） |
| 服务端 `rime_process_key` p50 / p95 | 0.046 / 1.156 | 0.045 / 1.243 | 0.043 / 1.154 | 持平 |
| 服务端 `req_key_events` p50 / p95 | 0.382 / 2.166 | 0.424 / 2.510 | 0.421 / 2.387 | +0.2–0.3 ms |
| 服务端 `wait_key_events`（互斥锁等待）p95 / max | 0.000 / 0.001 | 0.000 / 0.002 | 0.000 / 0.002 | 0 |
| 服务端 `update_ui` p50 / p95 | 0.037 / 0.070 | 0.037 / 0.069 | 0.037 / 0.067 | 持平 |

- **两轮 p95 波动**：compose 12.61 vs 12.86（+2.0%）；commit 6.15 vs 6.18（+0.5%）→ 远小于协议要求的 20%。
- **判定**：`max_sentences: 3` 与 emoji 默认关闭**没有引入延迟回归**；实测反而优于 M0 基线（M0 当轮存在更高系统负载；无论如何 p95 均远低于 50 ms 目标）。`rime_process_key` p95 ≈1.2 ms（与 M0 一致），长句多整句假设的开销在服务端可忽略。
- M0 记录的最大扰动 `srv_req 32770`（1 次 208 ms，部署/查询类非按键消息）与键路径无关；键路径 max 8.0 ms。

## 2. 多窗口并发（M3-0b）

- 目的：量化 `WeaselServerImpl` 全局 `g_api_mutex` 在两个客户端同时打字时的排队代价。
- 方法：`ime-m3/scripts/conc_controller.py`（+ `conc_worker.ps1`）。起 1 或 2 个空闲 WinForms 窗口，各自激活 Weasel TSF 配置；控制器用 `SendInput` 以脉冲方式（14 键 `nihao shurufa ` = 2 次上屏）注入，**双窗口模式在 A 脉冲后立即切前台到 B 再注入**，使 A 仍在排空队列时 B 已发起请求，人为放大重叠。单窗口组：20 轮 560 键；双窗口组：20 轮 × 2 窗口 1120 键。trace 开启。
- 证据：`logs/conc-single.json`、`logs/conc-dual.json`、`logs/trace-conc-single/`、`logs/trace-conc-dual/`；统计 `reports/latency-trace-conc-{single,dual}.{json,md}`。

| 场景 | 键数 | compose p50 / p95 / max (ms) | commit p50 / p95 (ms) | 服务端 wait_key_events p50 / p95 / p99 / max (ms) | 服务端 req_key_events p95 / max | 服务端 update_ui p95 / max |
|---|---|---|---|---|---|---|
| 单窗口脉冲 | 560 | 7.35 / 15.53 / 41.51 | 3.54 / 7.81 | 0 / 0 / 0 / 0 | 2.31 / 2.85 | 0.11 / 0.44 |
| 双窗口交替脉冲 | 1120 | 13.96 / 28.38 / 82.07 | 8.05 / 15.10 | **0 / 0.13 / 0.49 / 2.73** | 2.35 / 4.80 | 0.34 / 1.25 |

- 解读：
  - **互斥锁排队极小**：双窗口重叠下 `wait_key_events` p95 0.13 ms、max 2.73 ms（占服务端总处理 <1%），`req_key_events` p95 2.35 ms 与单窗口 2.31 ms 基本一致。服务端每键处理中位数 ~0.42 ms，两个窗口的请求即使撞车也只需等一个 ~0.4 ms 的临界区。
  - TSF 端到端在双窗口脉冲下约翻倍（p50 7.35→13.96 ms），主要来自**脉冲式注入下 OS/TSF 消息队列排队与两窗口抢前台**，而非服务端锁（对照 wait 仅 0.13 ms）。
  - 结论：**当前不需要为 `g_api_mutex` 做并发改造**；在 4M/31M 模型未集成前，服务端单请求 <1 ms，串行不构成瓶颈。若将来服务端出现 >10 ms 的重活（异步模型推理），再评估按窗口/会话拆分或异步二遍更新（M3 不做）。
  - 残余风险：本测试为人为重叠的极端打字速率（30 ms 脉冲），仍远低于用户体感阈值（compose p95 28 ms < 50 ms 目标）；未覆盖“部署/重载期间打字”场景（`srv_req 32770` 类长操作，M0 观测单次 208 ms，与并发无关，属已知运维窗口）。

## 3. 结论

- M3-0a：M2 配置修复下真机延迟 **无回归**（compose p95 12.6–12.9 ms，优于 M0 21.35 ms；commit p95 6.2 ms，优于 10.91 ms）；阈值判定通过（≤ 1.2×M0 且 ≤ 30 ms）。
- M3-0b：双窗口并发互斥锁等待 p95 0.13 ms / max 2.73 ms，**无需并发改造**；记录为后续若引入重模型时的观察项。
