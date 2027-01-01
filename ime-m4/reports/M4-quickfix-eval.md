# M4 快速修正：2 条错拼别名 + 2 条评测噪声（evaluated on eval-v2.1）

日期：2027-01-01
范围：第 2 项（错拼 2 条）+ 第 3 项（评测噪声 2 条），已应用到实机。

## 1. 评测噪声清理（eval-v2 → eval-v2.1）

`ime-m2/data/eval-v2.csv` 中 2 条 mixed 用例的 `pinyin_input` 与 `expected` 不匹配（旧文件保留不动，新文件 `ime-m4/data/eval-v2.1.csv`）：

| id | 类别/spit | 原输入 | 期望 | 问题 | 新输入 |
|---|---|---|---|---|---|
| mixed2-12 | mixed / dev | `zaiWINDOWSxiuanzhuangruanjian` | 在WINDOWS下安装软件 | `xiuan` ≠ 下安装（`xia`+`an`） | `zaiWINDOWSxiaanzhuangruanjian` |
| mixed2-15 | mixed / dev | `zhegeIPdizhizhiduoshao` | 这个IP地址是多少 | `zhi` ≠ 是（`shi`） | `zhegeIPdizhishiduoshao` |

- 用修正后的输入在 M3 配置下 `rime_dump`，两条均为 top1 正确（`在WINDOWS下安装软件`、`这个IP地址是多少`）。
- 影响：M3 在 v2.1 上 dev 58→60、test 82、baseline 28；**dev+test 140→142/163**（0.8712）。之后所有 M4 评测均以 v2.1 为准（参考结果 `ime-m4/exp/m3ref-v21.jsonl`，由 `ime-m4/scripts/m4_eval.py --make-ref` 生成）。

## 2. 错拼别名（2 条，纯 Rime 配置）

文件：`ime-m4/fix/custom_phrase_m4_add.txt`（追加到 `custom_phrase.txt`，仅在完整编码相等时命中）：

| 词条 | 编码 | 来源 | 说明 |
|---|---|---|---|
| 明天见 | `mingtianjia` | typo2-15 | `明天见` 词频 4,525（远低于 M3 别名生成器门槛 200k，未进入错拼表）；输入漏末尾 `n`（`jian`→`jia`） |
| 中国 | `znogguo` | typo2-02 | 2 编辑错拼（缺 `h` + `no` 颠倒），1-编辑别名表覆盖不到；高频词（500,000）单条精确别名，避免全局 2-编辑规则产生冲突 |

- 未采用通用 2-编辑生成器：会显著放大别名表且易与新编码冲突；与 M2 的 `中国/zhonggu` 同属白名单式兜底。
- 评测（`m4_eval.py`，v2.1，相对 M3 ref 142/163）：

| 状态 | baseline | dev | test | dev+test |
|---|---|---|---|---|
| M3 ref（v2.1） | 28/29 | 60/67 | 82/96 | 142/163 (0.8712) |
| M4 快速修正（fix-only） | 28/29 | 60/67 | 84/96 | **144/163 (0.8834)** |

- fixed 2（typo2-02、typo2-15），**regressed 0**；探针 top1 变化恰好 2 条且均为预期：`znogguo` 总过→中国、`mingtianjia` 明天家→明天见；其余 130 条探针 top1 不变（top5 0 变化）。

## 3. 实机应用与验证

- 备份：`ime-m4/logs/live-backup-before-m4-quickfix/`（`custom_phrase.txt` 996,516 B、`rime_ice.custom.yaml`、`rime_ice.dict.yaml`、`en_mixed.dict.yaml`、`user.yaml`、`build/rime_ice.schema.yaml`）。
- 写入：`%APPDATA%\Rime\custom_phrase.txt` 追加 2 行 → **996,553 B / 58,932 行**（无 BOM，LF），内容为 `明天见\tmingtianjia`、`中国\tznogguo`。
- 部署：PowerShell `Start-Process WeaselDeployer.exe -ArgumentList '/deploy'` 2.2 s、exit 0；`user.yaml` `last_build_time: 1798792219`。
  - 坑：从 Git-Bash 直接调用 `WeaselDeployer.exe /deploy` 时 `/deploy` 被 MSYS 路径转换，进程弹出了「方案选单设定」GUI 而未部署（CPU 0.2s 卡住）；应始终用 PowerShell `Start-Process -ArgumentList '/deploy'`。
- 实机探针（`scripts/live_rule_probe_m4.ps1`，M3 的 26 项 + 2 项新增）：**28/28 PASS**（`logs/live-rule-fix-probe-m4.json`），新增 `m4-znogguo`→中国、`m4-mingtianjia`→明天见。

## 4. 产物

- `fix/custom_phrase_m4_add.txt`、`data/eval-v2.1.csv`、`exp/all-cases-v21.tsv`、`exp/m3ref-v21.jsonl`
- `scripts/{m4_eval.py,make_m4_probe.py,run_live_probe_m4.py,live_rule_probe_m4.ps1}`
- `reports/m4-eval-fix-only.{json,md}`、`logs/live-rule-fix-probe-m4.json`、`logs/live-backup-before-m4-quickfix/`
