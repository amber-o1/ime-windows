# M4 实机应用报告：快速修正 + 万象语法模型

日期：2027-01-01

## 1. 实机写入

| 步骤 | 内容 | 证据/数值 |
|---|---|---|
| 备份 1（快速修正前） | `logs/live-backup-before-m4-quickfix/` | `custom_phrase.txt` 996,516 B、`rime_ice.custom.yaml`、`rime_ice.dict.yaml`、`en_mixed.dict.yaml`、`user.yaml`、`build/rime_ice.schema.yaml` |
| 快速修正 | `custom_phrase.txt` 追加 2 行（`明天见\tmingtianjia`、`中国\tznogguo`）→ **996,553 B / 58,932 行**（无 BOM，LF） | `deploy` exit 0、2.2 s；`user.yaml last_build_time 1798792219`；实机探针 28/28 |
| 备份 2（语法模型前） | `logs/live-backup-before-grammar/` | 保存快速修正后的全部配置与 build |
| 语法模型 | 复制 `wanxiang-lts-zh-hans.gram` 到 `%APPDATA%\Rime`（**383,997,996 B**，sha256 `f524299e34277883…a742b`） | 源文件 `ime-m4/models/wanxiang-lts-zh-hans.gram` |
| 配置 | `rime_ice.custom.yaml` = M2+M3 + `grammar/language: wanxiang-lts-zh-hans`、`collocation_max_length: 6`、`collocation_min_length: 2`、`collocation_penalty: -18`、`non_collocation_penalty: -6`、`weak_collocation_penalty: -100`、`rear_penalty: -18`、`translator/max_homophones: 8`、`contextual_suggestions: false` | 与 `ime-m4/fix/rime_ice.custom.yaml` 一致（`scripts/apply_m4_live.py` 写入，两者同源） |
| 部署 | PowerShell `Start-Process WeaselDeployer.exe -ArgumentList '/deploy'`：exit 0，**5.3 s**；`user.yaml last_build_time 1798794187` | `build/rime_ice.schema.yaml` 含 `grammar:` 块（language wanxiang-lts-zh-hans、collocation_max_length 6、collocation_min_length 2、penalties -18/-6/-100/-18）与 `max_homophones: 8` |

> 部署坑：从 Git-Bash 直接调用 `WeaselDeployer.exe /deploy` 时 `/deploy` 会被 MSYS 当作路径转换，进程打开「方案选单设定」GUI 而空转（CPU 0.2 s）；用 PowerShell `Start-Process -ArgumentList '/deploy'` 正常（M2/M3 无此问题是因为当时在 bash 命令行里参数碰巧未触发转换/或被正确解析；以后统一走 PowerShell）。

## 2. 离线复验（与实机同一份配置）

`m4_eval.py --tag final`（`fix/rime_ice.custom.yaml` 已含语法键，不再额外 `--grammar`）：
- M3 参考（eval-v2.1）：142/163（baseline 28/29、dev 60/67、test 82/96）
- **最终 M4 配置：156/163（0.9571）**（baseline 29/29、dev 63/67、test 93/96）
- fixed 16：homo-03/09/12/16/18/19/20/29/34/37/43/47/48、long-07、typo2-02、typo2-15；regressed 1：homo-45（签到→前导）
- 探针（132 条）top1 变化 2 条（即新增 2 错拼，预期内），top5 变化 16 条均为组句残片

## 3. 实机探针（开启语法模型后）

`run_live_probe_m4.py`（28 项：M2 5 + M3 15 + 技术词 5 + 对照 7 + 2 新错拼）→ **28/28 PASS**，`panel_seen true`，`logs/live-rule-fix-probe-m4.json`。

## 4. 实机延迟（ETW，10 轮 1670 键 + 100 上屏）

| 指标（ms） | M3 基线 r1（无语法） | M3 应用后（无语法） | **M4 语法模型（万象）** |
|---|---|---|---|
| compose_e2e p50 / p95 / p99 / max | 3.38 / 12.61 / 14.66 / 44.45 | 4.19 / 14.51 / 15.95 / 44.56 | **3.40 / 14.26 / 17.07 / 43.32** |
| commit_e2e p50 / p95 / p99 | 4.60 / 6.15 / 6.52 | 5.09 / 6.82 / 7.11 | **5.33 / 7.04 / 9.45** |
| rime_process_key p50 / p95 / p99 | 0.05 / 1.24 / 2.81 | 0.05 / 1.96 / 3.72 | **0.05 / 1.80 / 3.23** |
| req_key_events p50 / p95 | 0.42 / 2.51 | 0.52 / 3.58 | **0.36 / 2.75** |

- 与无语法状态相比：compose p95 14.51→14.26 ms（无回归/噪声内），commit p95 6.82→7.04（+0.22 ms、p99 +2.3 ms），服务端 `rime_process_key` p95 1.96→1.80 ms。**仍显著优于 M0 基线（compose p95 21.35、commit p95 10.91）。**
- 原始数据：`logs/trace-m4gram/`、`logs/workload-meta-m4gram.json`、`reports/latency-stats-m4gram.{json,md}`；分析脚本 `ime-m0/scripts/analyze_trace.py`。

## 5. 内存/稳定性（语法模型启用后，20 轮 ~4.5 分钟短 soak）

`scripts/soak_runner.py 20 70 15 logs/soak-m4gram.json`（3,340 键，17:06:56–17:11:17，exit 0，服务存活）：

| 指标 | baseline | 稳态（run） | final（空闲后） | 与无语法 30 min soak 对比 |
|---|---|---|---|---|
| Working Set (MB) | 30.0 | **76.2–76.8**（平坦） | 59.5 | 稳态 52.0–53.5 → **+23 MB**（384 MB gram 的 mmap 常驻页） |
| Private (MB) | 58.5 | 71.2–71.7 | 63.1 | 70.5–71.5（持平） |
| Handles | 276 | 387–388（平坦，t=15 s 达到后不再增长） | 360 | 305 → **+82**（gram 数据库文件句柄），4.5 分钟内无增长 |
| CPU 累计 (s) | 0.16 | 6.69（≈2.0 ms/键） | — | 1.7 ms/键（+0.3 ms/键） |
| Page faults | 8,144 | 20,913→21,117（平坦） | 21,121 | 无持续增长 |
| userdb (B) | 86,036→8,168（启动期 compaction） | 线性 9,270→25,700 | 26,158 | 与打字学习一致 |

- 结论：启用 384 MB 万象模型后，服务常驻 WorkingSet +≈23 MB、句柄 +≈82（均平坦无泄漏迹象），CPU 每键 +≈0.3 ms；与延迟测量（§4）一致，30 ms 预算内。**建议**：提权任务就绪后补一次 30 分钟带模型 soak 以确认句柄/内存在长时程同样平坦。

## 6. 回滚

1. 只回滚语法模型：把 `logs/live-backup-before-grammar/rime_ice.custom.yaml` 复制回 `%APPDATA%\Rime\rime_ice.custom.yaml`，删除 `%APPDATA%\Rime\wanxiang-lts-zh-hans.gram`（或改为 `grammar/language` 指向其他模型），`WeaselDeployer /deploy`，必要时 `WeaselServer.exe /q`。
2. 回滚到 M3（去掉 2 条错拼别名）：用 `logs/live-backup-before-m4-quickfix/custom_phrase.txt` 覆盖并部署。
