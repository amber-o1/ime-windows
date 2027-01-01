# ime-m3 — A 轨 M3：规则/生成增强、稳定性与 M3 发行版

本目录是「PC 中文输入法」A 轨（Rime / Weasel，GPL-3.0）M3 的全部产物。**不改 Weasel/Rime C++ 源码**，全部修复为纯 Rime 配置/词典/短语数据 + 脚本工具。

方案与结论见 `PLAN.md` 与 `reports/M3-report.md`。速览：

- **M3-0 复测**：M2 配置下延迟 compose p95 12.61–12.86 ms / commit p95 6.15–6.18 ms（优于 M0 21.35/10.91，无回归）；双窗口并发 `g_api_mutex` 等待 p95 0.13 ms（无需改造）；兼容矩阵 6 场景通过，wt.exe 端到端闭环。
- **M3-1 修复**：dev+test 129 → 134（M2）→ **140/163（0.8589）**，fixed +9 / regressed 0，baseline 28/29，top5 符号槽 0；探针 132 条中 70 条中文正常输入 top1 全不变、28 条预期变化。
  - 4 条缩写别名（sh/yx/nh/zg）
  - 58,857 条自动生成的高频词 1-编辑错拼别名（保护既有词条：zhonggou→中国、guangzou→广州、shenzhn→深圳 等）
  - 20 个小写英文技术词进入主词典（`en_mixed` 导入）：句内可切分（wozaidocker…→我在DOCKER里添加配置）+ 独立输入修正（sql→SQL、http→HTTP、udp→UDP 等）
- **M3-1b 实机**：已应用到 `%APPDATA%\Rime`，实机探针 26/26；应用后 compose p95 14.51 ms / commit 6.82 ms（+1.8 ms，仍优于 M0）。
- **M3-2 稳定性**：5,678 键 / 7.5 分钟 soak 无崩溃无泄漏；强杀 WeaselServer 后自动拉起、探针 26/26。
- **M3-3 发行版**：`dist/ime-windows-0.18.0.0-m3-setup.exe`（23,925,308 B，sha256 `73c66ac3c2b934ff4859a3b3abc650e06340f17c65263acc198c9e1fc1d1c2c4`）；管理员安装测试 **50/50 通过**（含实机探针 26/26；首轮 5 项为脚本子串计数 bug，修正后重跑干净通过）。

## 目录

```text
ime-m3/
  PLAN.md / README.md
  fix/
    rime_ice.custom.yaml        # emoji 默认关、max_sentences: 3（与 M2 相同）
    rime_ice.dict.yaml          # 原 rime-ice dict + import en_mixed
    en_mixed.dict.yaml          # 20 个小写英文技术词
    custom_phrase_m3_add.txt    # 4 缩写 + 58,857 错拼别名（994,716 B）
  scripts/
    build_typo_aliases.py       # 错拼别名生成器（可复现）
    eval_m3.py                  # 离线评测（对比 M2 基线 + 探针副作用）
    run_workload.py / conc_controller.py / conc_worker.ps1   # 延迟 & 多窗口并发
    live_rule_probe_m3.ps1 / run_live_probe_m3.py           # 实机 26 项探针
    soak_runner.py / crash_recovery.py                      # 稳定性 & 崩溃恢复
    install_test_m3.ps1 / run_install_test_admin.cmd        # 管理员端到端安装测试
    verify_install_state_m3.py                              # 5 项精确整行复算
    run_ps_sta.py
  data/
    probes-m3.tsv               # 132 条探针
    typo_aliases.tsv            # 生成器原始输出（与 fix add 表对应）
  exp/                          # rime-m3 / rime-m2base 离线副本、评测输出（可重建）
  packaging/
    build_installer.py / install-m3.nsi / assets/*
  dist/
    ime-windows-0.18.0.0-m3-setup.exe / SHA256SUMS.txt / build-info.json / makensis.log
  reports/
    M3-report.md / M3-baseline-perf.md / M3-compat-rerun.md / M3-rule-fixes.md
    M3-apply-report.md / M3-stability.md / M3-release.md
    m3-eval-v6-final.{json,md} / latency-stats-*.{json,md}
  logs/                         # trace、workload meta、probe、soak、crash、install-test、备份
```

## 复现

```powershell
cd E:\WorkBuddyData\2026-12-31-10-48-41\ime-m3
# 0) 错拼别名生成（已生成并固化在 fix/custom_phrase_m3_add.txt）
..\ime-m2\.venv\Scripts\python.exe scripts\build_typo_aliases.py --min-weight 200000 --protect-weight 5000
# 1) 离线评测（干净 M2 终态副本 exp/rime-m3）
..\ime-m2\.venv\Scripts\python.exe scripts\eval_m3.py --tag v6-final
# 2) 延迟复测（需 TraceEnabled=1 并重启 WeaselServer；脚本会预启动服务）
..\ime-m2\.venv\Scripts\python.exe scripts\run_workload.py 10 70 logs\workload-meta-r1.json
# 3) 实机探针（26 项）
..\ime-m2\.venv\Scripts\python.exe scripts\run_live_probe_m3.py
# 4) 稳定性 / 崩溃恢复
..\ime-m2\.venv\Scripts\python.exe scripts\soak_runner.py 34 70 15 logs\soak-m3.json
..\ime-m2\.venv\Scripts\python.exe scripts\crash_recovery.py
# 5) 打包 M3（会改变安装包哈希）
..\ime-m2\.venv\Scripts\python.exe packaging\build_installer.py
# 6) 管理员端到端安装测试（以管理员运行 E:\IME\run_m3_install_test.cmd）
```

## 归档

- 本地与远端分支 `m3`（含 m2/m1 提交历史），tag `v0.18.0.0-m3`；远端 `https://github.com/amber-o1/ime-windows`（通过本机已注册为 amber-o1 的 SSH 密钥推送，无需 PAT）。

## 约束与已知限制

- 训练/评测/别名数据全部来自 rime-ice 词典与自拟用例，**未采集用户输入**；许可沿用 M1 审计（GPL-3.0）。
- 同音长句 top1（19 条 long_sentence_ctx）需句级语法/语言模型，本版不做；`znogguo`（2 编辑）与低频词 `mingtianjia` 未覆盖。
- 已声明的探针取舍：`xiuan→喜欢`（漏 h 纠错）；`docker` 独立输入 top1 为大写 `DOCKER`；`nginx/dockerfile` 等 top5 会出现含 `IP/UDP/URL` 的组句旁支（top1 不变）。
- 实机应用备份在 `logs/live-backup-before-m3/`；回滚见 `reports/M3-apply-report.md`。
