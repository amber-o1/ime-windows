# M4 工程项：提权自动化、30 分钟 soak、提权窗口兼容

日期：2027-01-01

## 1. 提权自动化（一次性设置）

**问题**：`lenovo` 在 Administrators 组但日常是 UAC 筛选令牌（Medium），安装/卸载测试每次需要人工右键管理员运行脚本。

**方案**：注册一个最高权限、交互式的计划任务 `ime-elevated-runner`，作为"提权执行器"。之后本机 agent 只需写 job 文件并 `schtasks /run` 触发，即可在无需人工点 UAC 的情况下以管理员身份执行受控脚本（探针窗口仍在当前桌面会话内，会短暂占用键鼠）。

产物（`ime-m4/scripts/`）：
- `setup_elevated_task.ps1`（UTF-8 BOM，PS 语法校验通过）：管理员运行 → 创建 `E:\IME\elevated-runner\`、写 `run_job.cmd`、注册任务（当前用户、Interactive、RunLevel Highest、执行时限 2h、多实例忽略、电池友好），随后写入一个 smoke job（`whoami`/`net session`/完整性级别）并 `Start-ScheduledTask` 自检并打印日志。
- `setup_elevated_task.cmd`（ASCII CRLF，388 B，已复制到 **`E:\IME\setup_elevated_task.cmd`**）：用户右键 → 以管理员身份运行（**仅需一次**）。
- `elevated_run.py`（非管理员可跑）：`--whoami` 自检 / `--cmd-file FILE` / `--command "..."` / `--install-test m3`（直接跑 `ime-m3/scripts/install_test_m3.ps1`）。流程：写 `job.cmd` → 清 `job.done` → `schtasks /run /tn ime-elevated-runner` → 轮询 `job.done` → 打印 `job.log`。
- `run_elevated_compat.cmd`：提权窗口兼容探针（在提权进程里跑 `ime-m0/scripts/ime_app_probe.ps1 -Mode notepad -InputText "zhongguo "`，输出 `ime-m4/logs/matrix-notepad-elevated-m4.json`）。

运行器 `E:\IME\elevated-runner\run_job.cmd` 逻辑：执行同目录 `job.cmd`，stdout/stderr 写 `job.log`（含开始/结束时间与退出码），退出码写 `job.done`。任务动作固定为 `C:\Windows\System32\cmd.exe /c "E:\IME\elevated-runner\run_job.cmd"`。

**状态**：脚本已就绪（PS 语法解析 0 错误、Python AST 通过、CMD 为 ASCII CRLF、入口 `E:\IME\setup_elevated_task.cmd` 已落盘）。**任务尚未注册**，需用户在资源管理器右键 `E:\IME\setup_elevated_task.cmd` → 以管理员身份运行一次。完成后会在窗口打印 `elevated: yes / integrity: high` 和 `setup_elevated_task exit=0`；之后可随时发消息让我继续验证（`elevated_run.py --whoami`）。

**安全边界**：`E:\IME\elevated-runner\job.cmd` 会被以最高权限执行，任何能写该目录的本机进程都等同于拥有免提示提权路径。测试期结束后建议删除：`schtasks /delete /tn ime-elevated-runner /f` 并删除 `E:\IME\elevated-runner` 目录。任务只对当前登录用户、仅交互式会话有效。

## 2. 30 分钟连续输入 soak（补 M3 压缩为 7.5 分钟的欠账）

状态：实机 `%APPDATA%\Rime` 为 M4 快速修正（M3 + 2 条错拼别名；**不含语法模型**），`scripts/soak_runner.py 135 70 30 logs/soak-m4.json`；同一采集脚本每 30 s 采样 `WeaselServer` 内存/句柄/CPU 与 `rime_ice.userdb` 体积。

| 指标 | baseline | 稳态（run 样本后 80%） | final（空闲 2 s 后） | 结论 |
|---|---|---|---|---|
| 采样数 | — | 60 run + 1 baseline | 61 | 16:31:31→17:00:53（29m22s） |
| 键数 | — | 22,545（135 轮，meta.keys 一致） | — | workload exit 0，服务存活至结束 |
| Working Set (MB) | 30.0 | 52.0–53.5（末次 53.5） | 37.0 | 上升后平坦，空闲回落；无单调增长 |
| Private (MB) | 58.8 | 70.5–71.5 | 63.0 | 同上（对比 M3 soak 稳态 70.1–70.9，一致） |
| Handles | 276 | 305（t=180 s 起恒定 305） | 284 | 全程平台，无泄漏 |
| CPU 累计 (s) | 0.12 | 39.11 | — | ≈1.7 ms/键（服务端） |
| Page faults | 8,129 | 14,511→17,346 | 17,680 | 前期工作集扩张后 1.4–1.5 万平台，尾段小幅增长 |
| `rime_ice.userdb` (B) | 8,390 | 单调 9,904→135,907 | 135,907 | 线性学习写入（≈5.7 B/键），非泄漏（对比 M3 14.7→41.8 KB、≈4.8 B/键） |

- 无崩溃、无句柄/内存单调增长；userdb 单调增长为"打字学习"的正常写入（结束即停）。
- 对比 M3 soak（34 轮/5,678 键）：WorkSet 稳态 49–50.2 MB、Private 70.1–70.9 MB、Handles 308→287、CPU 15.69 s——本次稳态 top 值高约 3 MB，与短语表/词库累积及样本窗口更长一致，不构成回归。

## 3. 提权窗口兼容复跑

待提权任务注册后执行 `elevated_run.py --cmd-file ime-m4/scripts/run_elevated_compat.cmd`，读取 `ime-m4/logs/matrix-notepad-elevated-m4.json` 对比 M0 结果（`ime-m0/logs/matrix-notepad-elevated.json`：readback 中国、cand_seen true）。当前状态：**pending（待用户一次性右键管理员）**。

## 4. 可选 Spike（4M 同步 Filter 计量）

未执行（M4-3 计划中标为可选，需另行确认）。
