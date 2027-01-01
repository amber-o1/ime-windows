# M3 实机应用与复验报告（2027-01-01）

- 目标：把 M3 规则/生成修复（`ime-m3/fix/`）应用到本机 `%APPDATA%\Rime`（小狼毫 `0.18.0.0-m2`，安装目录 `E:\IME\WeaselM1`），并验证功能、延迟与回滚路径。
- 结论：**实机探针 26/26 通过**；应用后延迟 p95 **14.51 ms**（compose）/ **6.82 ms**（commit），仍显著优于 M0 基线（21.35 / 10.91 ms）；修复后无回退。

## 1. 应用内容

| 文件 | 来源 | 实机大小 / sha256 前缀 |
|---|---|---|
| `%APPDATA%\Rime\rime_ice.custom.yaml` | `ime-m3/fix/rime_ice.custom.yaml`（M2 两项：emoji 默认关、`max_sentences: 3`） | 218 B / `af917896…` |
| `%APPDATA%\Rime\rime_ice.dict.yaml` | `ime-m3/fix/rime_ice.dict.yaml`（原文件 + `import_tables` 增 `- en_mixed`） | 1,486 B / `b997003d…` |
| `%APPDATA%\Rime\en_mixed.dict.yaml` | `ime-m3/fix/en_mixed.dict.yaml`（20 个小写英文技术词） | 629 B / `7589d5da…` |
| `%APPDATA%\Rime\custom_phrase.txt` | 原 1,800 B（原始 + M2 5 别名）追加 `fix/custom_phrase_m3_add.txt`（4 缩写 + 58,858 错拼别名，去重后净增 58,861 行） | 996,516 B / `6615e34c…` |

- 备份（应用前）：`ime-m3/logs/live-backup-before-m3/`（`custom_phrase.txt` 1,800 B、`rime_ice.custom.yaml` 506 B、`rime_ice.dict.yaml` 1,407 B、`user.yaml`）。
- 部署：`WeaselServer.exe /q` → `WeaselDeployer.exe /deploy`（增量重建 rime_ice 词典/表，约 14 s 完成，`user.yaml last_build_time=1798772128`）。
- 编译产物核对：`build/rime_ice.schema.yaml` 中 emoji `reset: 0`、`translator/max_sentences: 3`；`build/rime_ice.table.bin` 60,660,160 B / `rime_ice.prism.bin` 40,852 B 均为部署时刻重建。
- 测量期间临时开启 `TraceEnabled=1`，测完已恢复 `0` 并停止服务。

## 2. 实机功能探针（`scripts/live_rule_probe_m3.ps1`，26 项）

真实 TSF 注入 + 字母/空格提交，读回文本框提交文本（JSON：`logs/live-rule-fix-probe-m3.json`，`passed=26/total=26`）：

| 类别 | 输入 → 提交 | 结果 |
|---|---|---|
| M2 回归（5） | zhonggu→中国、beijin→北京、niho→你好、nihap→你好、jintiantianqihenha→今天天气很好 | ✅ 5/5 |
| M3 缩写（4） | sh→上海、yx→邮箱、nh→你好、zg→中国 | ✅ 4/4 |
| M3 错拼别名（3） | zhonggou→中国、guangzou→广州、shenzhn→深圳 | ✅ 3/3 |
| M3 句内小写英文（2） | wozaidockerlitianjiapeizhi→我在DOCKER里添加配置；kubernetesjiqunbushu→Kubernetes集群部署 | ✅ 2/2 |
| M3 小写技术词独立输入（5） | sql→SQL、gpu→GPU、sdk→SDK、bash→Bash、docker→DOCKER | ✅ 5/5 |
| 中文正常输入对照（7） | ha→哈、gu→古、ho→后、pinggu→评估、hao→好、pingguo→苹果、nihao→你好 | ✅ 7/7（与 M2 一致，无误伤） |

## 3. 应用后延迟复测（10 轮 1670 键，方法同 M3-0a）

证据：`logs/trace-m3-applied/`、`logs/workload-meta-m3applied.json`、`reports/latency-stats-m3-applied.{json,md}`。

| 指标 (p50 / p95 ms) | M0 基线 | M3-0a（应用前，2 轮区间） | **M3 应用后** | 相对应用前 |
|---|---|---|---|---|
| compose_e2e_cb | 4.33 / 21.35 | 3.38 / 12.61–12.86 | **4.19 / 14.51** | +0.81 / +1.8 ms |
| commit_e2e_cb | 7.91 / 10.91 | 4.59 / 6.15–6.18 | **5.09 / 6.82** | +0.5 / +0.7 ms |
| ipc_keydown_eaten | 1.37 / 2.59 | 1.44 / 2.75–3.00 | **2.12 / 4.99** | +0.68 / +2.0 ms |
| rime_process_key | 0.046 / 1.156 | 0.045 / 1.154–1.243 | **0.048 / 1.96** | +0.8 ms（p95） |
| req_key_events | 0.382 / 2.166 | 0.422 / 2.387–2.510 | **0.521 / 3.576** | +0.30 / +1.1 ms |
| update_ui | 0.037 / 0.070 | 0.037 / 0.067–0.069 | **0.049 / 0.094** | +0.02 ms |

- 代价主要来自 59k 行 `custom_phrase.txt`（`rime_process_key` p95 +0.8 ms、服务端应答 +1.1 ms）。
- 判定：compose p95 14.51 ms 仍 **低于 M0 基线 21.35 ms**，远低于 30 ms 目标；commit p95 6.82 ms 低于 M0 10.91 ms。**在预算内，接受**。
- 备注：应用前两轮与 M3 应用后轮次各自的 `compose max` 均 ≈44.5 ms（同一 IO/调度尾刺，与应用无关）。

## 4. 回滚

1. 用 `ime-m3/logs/live-backup-before-m3/` 的 4 个文件覆盖回 `%APPDATA%\Rime`（并删除 `en_mixed.dict.yaml`）；
2. 停 `WeaselServer` → `WeaselDeployer.exe /deploy` → 重新启动；
3. 回归验证：`scripts/run_live_probe_m3.py` 中 M2 组与中文对照组仍应通过（M3 组恢复 M2 行为）。
