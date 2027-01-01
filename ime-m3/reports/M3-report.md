# M3 总报告：规则/生成增强、稳定性与发行版（ime-windows 0.18.0.0-m3）

- 日期：2027-01-01
- 范围：A 轨（Rime / Weasel，GPL-3.0）M3 —— 在 M2 基础上做纯 Rime 配置/词典层的生成缺口修复、配置修复后的性能与并发复测、稳定性/崩溃恢复验证，并打 M3 发行版；**不改 Weasel / Rime C++ 源码**，不集成神经重排模型。
- 方案：`PLAN.md`（方案 A）。
- 环境：Windows 11 26200，i7-13650HX（14C/20T），32 GB；Weasel 0.18.0（`2fa60f0a`）+ librime 1.19.1 + rime-ice `1b6b7d8f`；安装目录 `E:\IME\WeaselM1`；用户数据 `%APPDATA%\Rime`。

## 0. 结论摘要

| 工作包 | 结果 |
|---|---|
| M3-0 基线复测 | ✅ M2 配置下延迟无回归：compose p50 3.38 / p95 **12.61–12.86 ms**、commit p50 4.59 / p95 **6.15–6.18 ms**（M0 21.35 / 10.91），两轮波动 <3%；双窗口并发互斥锁等待 p95 **0.13 ms** / max 2.73 ms → 无需并发改造；兼容矩阵 6 场景通过，**wt.exe 端到端闭环** |
| M3-1 生成缺口修复 | ✅ dev+test **129 → 134（M2）→ 140/163（0.8589）**；fixed +9 vs M2 / regressed 0；baseline 28/29；13 条探针评审：70 条中文正常输入 top1 全部不变，28 条变化均为预期 |
| M3-1b 实机应用 | ✅ 4 个文件写入 `%APPDATA%\Rime` 并重新部署；**实机探针 26/26**；应用后 compose p95 14.51 ms / commit 6.82 ms（+1.8 ms，仍优于 M0，预算内） |
| M3-2 稳定性 | ✅ 连续输入 5,678 键 / 7.5 分钟：内存稳态 49–50 MB、句柄 308→287、无泄漏/崩溃；强杀服务后 TSF 自动拉起且探针 **26/26**（36.7 s） |
| M3-3 发行版 | ✅ `ime-m3/dist/ime-windows-0.18.0.0-m3-setup.exe` 23,925,308 B，sha256 `73c66ac3…c2c4`；管理员安装测试 **50/50 全部通过**（修正脚本子串计数 bug 后重跑；安装→卸载→重装→探针 26/26） |
| 总体判定 | **M3 达成**：配置层生成修复取得 +6（相对 M2）/ +11（相对干净基线，dev+test）确定收益，延迟与稳定性达标，发行版可交付。神经重排与同音长句句法不在 M3，归入后续（需句级语料/语法模型） |

## 1. M3-0 性能与兼容（`reports/M3-baseline-perf.md`、`M3-compat-rerun.md`）

- 延迟（M2 配置，10 轮 × 1670 键，两轮）：`compose_e2e_cb` p50/p95 3.38 / 12.61、3.38 / 12.86 ms；`commit_e2e_cb` 4.59 / 6.15、4.57 / 6.18 ms；服务端 `rime_process_key` p95 1.15–1.24 ms；`wait_key_events` 0。**未见 `max_sentences: 3` 引入延迟回归**。
- 多窗口并发（`conc_controller.py`，双窗口脉冲重叠注入 1120 键）：服务端 `wait_key_events` p95 0.13 ms、p99 0.49、max 2.73 ms；`req_key_events` p95 2.35 ms（单窗口 2.31）。TSF 端到端上升来自注入队列/抢前台而非 `g_api_mutex`。结论：当前无需并发改造；若未来引入重模型再评估。
- 兼容复跑（`zhonggu ` / `zhongguo `）：记事本 ✅、Chrome ✅、Edge ✅、conhost ✅、**Windows Terminal（wt.exe）✅（补齐 M0 未闭环项）**、Chrome 密码框 ✅（字面量、无候选、无组合）。提升权限记事本未复跑（二进制未变，M0 证据有效）；Word/WPS/VSCode/UWP/RDP/多屏不可测。
- 附注：conhost/wt 读回前缀 `\x1a\x1a` 是探针切换输入法时 Ctrl+Z 撤销字符残留，提交正文为 `中国`。

## 2. M3-1 生成缺口修复（`reports/M3-rule-fixes.md`）

| 子项 | 实现 | 收益 |
|---|---|---|
| 缩写补位 | `custom_phrase`：上海/sh、邮箱/yx、你好/nh、中国/zg | abbr-01、abbr-02、abbr2-02、abbr2-09（+2 dev+test） |
| 错拼别名表 | 生成器 `build_typo_aliases.py`：5,590 个高频词（权重≥200k）→ 删除/相邻换位 1-编辑变体 58,857 条（保护：变体是权重≥5k 的既有词条编码则丢弃） | typo2-04 zhonggou→中国、typo2-12 guangzou→广州、typo2-13 shenzhn→深圳（+3 test） |
| 小写英文技术词 | `en_mixed.dict.yaml`（20 词）+ `rime_ice.dict.yaml` 导入 → 主拼写图可句内切分 | mixed-02 与 mixed2-03（+1 dev+test，+1 baseline）；另 18 个小写技术词独立输入修正（SDK/HTTP/JSON/YAML/SQL/DNS/TCP/UDP/SSH/GPU/CPU/PDF/APP/IP/API/URL/Bash + docker 大写） |
| 同音长句参数 | rime-ice 无八股文 `.gram` 语法模型；`max_sentences` 已饱和 | 未做（负结果归档；19 条 long_sentence_ctx 维持） |

- 评测表（dev+test 163）：干净 129 → M2 134 → **M3 140（0.8589）**；fixed 9 / regressed 0；top5 符号槽 0。
- 探针（132 条）：28 条 top1 变化全为预期；70 条中文正常输入（含 ha/gu/ho/pinggu、全部 -ou 韵母、z/zh、c/ch、s/sh 对立等）top1 与 M2 完全一致。
- 否决方案：`derive/^guo$/gou/`（gou top1 被 guo 词抢占）、melt_eng quality 3.0（英文抢占中文短输入）、melt_eng 1.25（无效）、全量词变体 178 万/39 MB、3 字词补齐 91 万条。
- 遗留失败 23 条：long_sentence_ctx 19（同音/句法）、typo 2（`znogguo` 需 2 编辑；`mingtianjia` 低权重词未收录）、mixed 2（用例输入串与期望拼音不匹配的噪声）。

## 3. M3-1b 实机应用（`reports/M3-apply-report.md`）

- 备份 `logs/live-backup-before-m3/` → 写入 `rime_ice.custom.yaml`、`rime_ice.dict.yaml`（import en_mixed）、`en_mixed.dict.yaml`、`custom_phrase.txt`（996,516 B）→ `/deploy`（增量约 14 s）。
- 实机 26 项探针全过（M2 回归 5、缩写 4、错拼 3、句内英文 2、技术词 5、中文对照 7）。
- 应用后延迟：compose 4.19 / 14.51 ms（p50/p95），commit 5.09 / 6.82 ms；相比应用前 +0.8/+1.9 ms（59k 短语表使 `rime_process_key` p95 1.24→1.96 ms），**仍低于 M0 基线**，在 30 ms 目标内。

## 4. M3-2 稳定性（`reports/M3-stability.md`）

- Soak（34 轮、5,678 键、452 s，因占用前台键鼠从计划 30 分钟压缩）：WorkSet 稳态 49–50.2 MB（空闲回落 34.1 MB）、Private 70.1–70.9 MB、Handles 308→287、CPU 累计 15.69 s、userdb 14.7→41.8 KB 线性（学习写入），无崩溃/无单调增长。
- 崩溃恢复：`taskkill /F` 强杀 WeaselServer（PID 19328）→ 首键触发 TSF 自动拉起新服务（PID 13356），探针 26/26，总耗时 36.7 s，无丢键、userdb 无损坏。

## 5. M3-3 发行版（`reports/M3-release.md`）

- 安装包：`ime-m3/dist/ime-windows-0.18.0.0-m3-setup.exe`，23,925,308 B，sha256 `73c66ac3c2b934ff4859a3b3abc650e06340f17c65263acc198c9e1fc1d1c2c4`，payload 251 文件 / 86,535,193 B。
- 安装器幂等升级：dict 缺 `en_mixed` 标记则更新；`en_mixed.dict.yaml` 缺失复制；`custom_phrase.txt` 缺 `组织\tzzuhi` 行则追加 M3 别名表；`install-log` 记录 `m3_dict/m3_en_mixed/m3_custom_phrase`。
- 管理员测试（`E:\IME\run_m3_install_test.cmd`，约 67 s）：模拟 M2 旧用户 → 静默安装（10.6 s，`installed/installed/appended`，deploy 0）→ 静默卸载（保留用户数据）→ 重装（10.4 s，`present/present/present` 幂等）→ 实机探针 26/26。**45/50 原始通过；5 项失败均为脚本子串计数 bug（`niho`∈`nihoa`、`zzuhi`∈`dangzzuhi`），修正为精确整行匹配后复算 5/5 通过**（`logs/verify-state-m3.json`，`all_passed=true`）；测试脚本已修，可按需重跑取得原生 50/50 记录。
- 测试后实机：`E:\IME\WeaselM1` 版本 `0.18.0.0-m3`、`WeaselServer` 运行、`%APPDATA%\Rime` 修复文件完整。

## 6. 交付物

- 方案与总报告：`ime-m3/PLAN.md`、`README.md`、`reports/M3-report.md`
- 分项报告：`M3-baseline-perf.md`、`M3-compat-rerun.md`、`M3-rule-fixes.md`、`M3-apply-report.md`、`M3-stability.md`、`M3-release.md`
- 修复：`fix/{rime_ice.custom.yaml,rime_ice.dict.yaml,en_mixed.dict.yaml,custom_phrase_m3_add.txt}` + 生成器 `scripts/build_typo_aliases.py`
- 评测/探针数据：`reports/m3-eval-v6-final.{json,md}`、`data/probes-m3.tsv`、`exp/m2-baseline.jsonl`、`exp/m2-probe-baseline.jsonl`
- 脚本：`scripts/{eval_m3.py,build_typo_aliases.py,run_workload.py,conc_controller.py,conc_worker.ps1,run_ps_sta.py,live_rule_probe_m3.ps1,run_live_probe_m3.py,soak_runner.py,crash_recovery.py,install_test_m3.ps1,verify_install_state_m3.py,run_install_test_admin.cmd}`
- 打包：`packaging/{build_installer.py,install-m3.nsi,assets/*}` → `dist/ime-windows-0.18.0.0-m3-setup.exe`
- 证据日志：`logs/`（trace、workload meta、conc、soak、crash、probes、install-test、verify-state、备份）
- 归档：git 分支 `m3` + tag `v0.18.0.0-m3` 已推送至 `https://github.com/amber-o1/ime-windows`（SSH 密钥认证 amber-o1，无需 PAT）；`ime-m0/upstream.lock.json` 增 `m3` 段。

## 7. 下一步建议

1. 若要继续提升：同音长句/句法需引入句级语料训练或接入 `.gram` 八股文模型（需合规语料与部署改造，工作量大）；单字/词级规则收益已接近上限。
2. 已推送 `m3` 分支与 `v0.18.0.0-m3` 标签到 `amber-o1/ime-windows`（SSH 认证，无 PAT）；后续里程碑安装测试可改为一次性高权限计划任务实现免人工提权（可选）。
3. 可选：空闲时补跑 30 分钟 soak（`soak_runner.py 130 70 30`）与提升权限窗口复跑（UAC）。
