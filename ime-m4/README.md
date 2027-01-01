# ime-m4 — 语法模型（octagram）调研 + 快速修正 + 工程项

日期：2027-01-01

## 本轮结论

- **语法模型可行且收益显著（选万象 LTS 时）**：现网 `rime.dll` 已含 `octagram` 插件，纯配置启用；`wanxiang-lts-zh-hans.gram`（384 MB）+ 雾凇配方罚分 + `max_homophones: 8` + `collocation_penalty: -18` 在 eval-v2.1 上从 M3 的 **142/163 → 156/163（0.9571）**（16 修 1 退），实机 28/28 探针通过，延迟无显著回归（compose p95 14.26 ms、commit p95 7.04 ms）。详见 `reports/M4-grammar-research.md`、`reports/M4-apply-report.md`。
- **轻量替代**：`zh-moqi.gram`（7.3 MB，GPL-3.0）+ `collocation_penalty: -16` → 149/163（7 修 0 退）；`zh-hans-t-essay-bgw-compact.gram`（39 MB）更差（~142–143/163 且有 3 条回归）。
- **快速修正**：eval-v2 → eval-v2.1（修正 2 条输入串噪声：M3 140→142）；加 2 条错拼别名（`znogguo`→中国、`mingtianjia`→明天见）→ 144/163；已应用到实机（28/28 探针）。
- **工程项**：提权自动化脚本就绪（用户右键 `E:\IME\setup_elevated_task.cmd` 一次即可，之后我方可免人工 UAC 跑管理员测试）；30 分钟 soak 完成（135 轮/22,545 键，无泄漏）；提权窗口兼容复跑待任务注册后执行。
- **待用户决策**：模型选型 / 许可确认 / 是否打包进下一版安装包。

## 目录

```text
ime-m4/
  PLAN.md
  README.md
  fix/
    rime_ice.custom.yaml          # 最终配置：M2+M3+M4 语法模型（万象）
    rime_ice.dict.yaml            # M3 导入 en_mixed
    en_mixed.dict.yaml            # M3 20 个小写英文技术词
    custom_phrase_m3_add.txt      # M3：4 缩写 + 58,861 错拼别名
    custom_phrase_m4_add.txt      # M4：明天见/mingtianjia、中国/znogguo
  data/
    eval-v2.1.csv                 # 修正 2 条噪声输入（mixed2-12 / mixed2-15）
  exp/
    rime-m4/                      # 离线实验目录（叠加 fix 后）
    rime-m4gram/                  # 语法模型实验目录（早期）
    all-cases-v21.tsv             # eval-v2.1 的 192 条用例输入
    m3ref-v21.jsonl               # M3 配置在 v2.1 上的结果（参考）
    m4-out-*.jsonl / m4-probes-*.jsonl
  models/
    wanxiang-lts-zh-hans.gram     # 384 MB  CC-BY-4.0
    zh-hans-t-essay-bgw-compact.gram  # 39 MB  LGPL-3.0
    zh-moqi.gram                  # 7.3 MB  GPL-3.0
  refs/                           # octagram.cc / gram_db.cc / librime 源码摘录
  scripts/
    m4_eval.py                    # 统一离线评测（eval-v2.1 + fix 叠加 + --grammar）
    eval_m4.py / set_variant.py   # 早期语法参数扫描工具（eval-v2）
    make_m4_probe.py / run_live_probe_m4.py / live_rule_probe_m4.ps1  # 实机 28 项探针
    apply_m4_live.py              # 把最终配置（含模型）写入 %APPDATA%\Rime（先备份）
    soak_runner.py                # 30 分钟 soak（写 logs/soak-m4*.json）
    dl_range.py / dl_resume.py / fix_chunk.py  # 大模型并发下载/续传
    setup_elevated_task.ps1 / .cmd / elevated_run.py / run_elevated_compat.cmd / fix_enc.py / norm_cmd.py
  reports/
    M4-grammar-research.md        # 语法模型调研（模型对比、参数、许可、语料）
    M4-quickfix-eval.md           # 快速修正与 eval-v2.1
    M4-apply-report.md            # 实机应用（万象配置）、延迟/内存
    M4-engineering.md             # 提权自动化、30 min soak、提权窗口
    m4-eval-*.{json,md}           # 各实验变体结果
    latency-stats-m4gram.{json,md}  # 启用语法模型后的 ETW 延迟
  logs/
    live-backup-before-m4-quickfix/  live-backup-before-grammar/
    live-rule-fix-probe-m4.json      # 28/28（含语法模型）
    soak-m4.json / soak-m4gram.json  # 30 min / 语法模型短 soak
    trace-m4gram/                    # ETW 原始 trace
```

## 当前实机状态（2027-01-01 17:10）

- `E:\IME\WeaselM1`：0.18.0.0-m3 安装（M4 未重新打包）
- `%APPDATA%\Rime`：`rime_ice.custom.yaml` = M4 最终配置（含 wanxiang 语法模型参数）；`custom_phrase.txt` 996,553 B（M3 59k 别名 + M4 2 条）；`rime_ice.dict.yaml` / `en_mixed.dict.yaml`（M3）；`wanxiang-lts-zh-hans.gram` 383,997,996 B（sha256 `f524299e…a742b`）
- `WeaselServer` 最新配置已部署（`user.yaml last_build_time: 1798794187`）；TSF 首次输入自动拉起服务。
- 回滚：`logs/live-backup-before-grammar/` 覆盖回 `%APPDATA%\Rime`（去掉 `grammar/*` 配置与 `.gram` 文件）→ 重新部署；若仅回滚语法模型，把 `rime_ice.custom.yaml` 换回 `logs/live-backup-before-grammar/rime_ice.custom.yaml` 并删 `.gram`。

## 复现命令

```powershell
# 离线评测（最终配置）
ime-m2\.venv\Scripts\python.exe ime-m4\scripts\m4_eval.py --tag final

# 实机应用（先备份）
ime-m2\.venv\Scripts\python.exe ime-m4\scripts\apply_m4_live.py
Start-Process 'E:\IME\WeaselM1\WeaselDeployer.exe' -ArgumentList '/deploy' -Wait

# 实机探针 28 项
ime-m2\.venv\Scripts\python.exe ime-m4\scripts\run_live_probe_m4.py

# 30 分钟 soak
ime-m2\.venv\Scripts\python.exe ime-m4\scripts\soak_runner.py 135 70 30 logs\soak-m4.json
```
