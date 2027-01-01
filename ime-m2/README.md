# ime-m2 — A 轨 M2：离线数据与轻量重排模型

本目录是「PC 中文输入法」A 轨（Rime / Weasel，GPL-3.0）M2 的产物：**评测集 v2、离线候选导出、4M / 31.5M 级字符语言模型、ONNX 导出与 CPU 延迟基准、离线解码原型**。

结论速览（详见 `reports/M2-report.md`）：

- **数据/工具链**：已建成并跑通（rime_dump 192 例、eval-v2 203 条、2 个模型检查点/4 个 ONNX 文件）。
- **准确率**：`emoji_filter` 规则基线在 dev+test 上 130/163（+1，`xx→学习`），并把 Rime top5 中的 **38 个 emoji/符号槽位清零**；纯字符 LM 重排 **没有净收益**（4M 0 fixed/0 regressed，31M 1 fixed/2 regressed）；长句失败主要是**生成缺口**（候选池本身不含正确句子：dev+test 非标点 155 条中 32 条，仅 2 条是排序缺口）。
- **延迟（M3 门槛②初判）**：4M ONNX 在 8 线程下 B10×L8 p95 **4.31 ms**、B20×L16 p95 **11.29 ms**（1 线程分别为 10.17 / 41.26 ms），同步集成在预算内但**当前准确率收益为零**；31M 同步不可行（1 线程 B10×L8 p95 71.9 ms、8 线程 21.3 ms），必须异步。
- **离线解码原型（探索性）**：4M 字符 LM 驱动词典格 n-best 解码 2/57，远差于 Rime 37/57 —— 仅词典语料训出的字符 LM 不足以替代 Rime 句法模型。
- **规则/生成修复（`fix/`，纯 Rime 配置）**：emoji 默认关闭 + `max_sentences: 3` + 5 条精确编码纠错别名 → dev+test **134/163（0.822）**（原 129/163），修复 7 条、0 回退，top5 符号槽 38→0，recall@10 123→134；详见 `reports/M2-rule-fixes.md`。已应用到实机 `%APPDATA%\Rime`，实机输入探针 12/12。
- **M2 发行版（`packaging/` → `dist/`）**：`dist/ime-windows-0.18.0.0-m2-setup.exe`（23,535,361 B，sha256 `65243399…cb272`），内置上述修复（新装走 preset，旧用户幂等升级）；管理员端到端安装测试 **41/41 通过**（安装→卸载→重装，含升级分支 `installed/appended` 与幂等 `skipped_existing/present`，重装后实机探针 12/12），见 `reports/M2-release.md`。

## 目录

```text
ime-m2/
  README.md
  tools/
    rime_dump.cpp / build_rime_dump.cmd / rime_dump.exe / rime.dll
  scripts/
    eval_rule_patch.py      # 规则补丁离线评测
    make_eval_v2.py         # 评测集 v2 生成（basline32 + 171 条新用例）
    run_dump.py             # 调 rime_dump 导出候选（2 页 10 候选）
    build_lm_corpus.py      # 从 rime-ice 词典构建 LM 语料与词表
    train_lm.py             # 训练 4M / 31M 字符级因果 LM
    export_onnx.py          # 导出 ONNX fp32 + int8，并做数值一致性校验
    lm_score.py / eval_lib.py / baseline_eval.py / eval_rerank.py / bench_latency.py
    neural_decoder_proto.py # 探索性格解码原型
  fix/
    rime_ice.custom.yaml / custom_phrase_m2.txt   # 可部署规则修复
  packaging/
    build_installer.py / install-m2.nsi           # M2 打包脚本（preset 叠加修复 + 幂等升级步骤）
    assets/README.txt / THIRD-PARTY-NOTICES.md    # M2 版随包文档
  dist/
    ime-windows-0.18.0.0-m2-setup.exe / SHA256SUMS.txt / build-info.json / makensis.log
  data/
    eval-v2.csv / eval-v2-candidates.jsonl / baseline32.tsv / baseline32-candidates.jsonl
    lm_vocab.json / lm_words.tsv / lm_train.txt / lattice_lexicon.pkl
  models/
    lm_4m.pt / lm_4m.onnx(+.data) / lm_4m_int8.onnx
    lm_31m.pt / lm_31m.onnx(+.data) / lm_31m_int8.onnx
  reports/
    M2-report.md / M2-rule-fixes.md / M2-release.md / rule-fixes-eval.{json,md}
    baseline-eval-v2.{json,md} / rerank-eval.{json,md}
    latency-onnx.{json,md} / neural-decoder-proto.{json,md}
  logs/  # 训练/导出日志、实机探针、M2 安装测试与修复前备份
  .venv/ # 本地虚拟环境（CUDA 无关，CPU torch/onnx/onnxruntime/pypinyin）
```

## 复现（按顺序）

```powershell
cd E:\WorkBuddyData\2026-12-31-10-48-41\ime-m2
# 0) 编译候选导出器（需 VS2022 BuildTools，见 tools/build_rime_dump.cmd）
cmd /c tools\build_rime_dump.cmd
# 1) 评测集与候选
.\.venv\Scripts\python.exe scripts\make_eval_v2.py
.\.venv\Scripts\python.exe scripts\run_dump.py
.\.venv\Scripts\python.exe scripts\baseline_eval.py
# 2) 语料与模型
.\.venv\Scripts\python.exe scripts\build_lm_corpus.py
.\.venv\Scripts\python.exe scripts\train_lm.py --size 4m  --steps 1400 --batch 256 --out models\lm_4m.pt
.\.venv\Scripts\python.exe scripts\train_lm.py --size 31m --steps 400  --batch 128 --out models\lm_31m.pt
.\.venv\Scripts\python.exe scripts\export_onnx.py --ckpt models\lm_4m.pt
.\.venv\Scripts\python.exe scripts\export_onnx.py --ckpt models\lm_31m.pt
# 3) 评测与延迟
.\.venv\Scripts\python.exe scripts\eval_rerank.py --ckpts models\lm_4m.pt models\lm_31m.pt
.\.venv\Scripts\python.exe scripts\bench_latency.py --trials 80
.\.venv\Scripts\python.exe scripts\neural_decoder_proto.py
```

## M2 发行版与实机应用

```powershell
cd E:\WorkBuddyData\2026-12-31-10-48-41\ime-m2
# 构建 M2 安装包（重打包会改变哈希）
.\.venv\Scripts\python.exe packaging\build_installer.py
# 实机应用（已执行）：复制 fix 文件到 %APPDATA%\Rime 后
& 'E:\IME\WeaselM1\WeaselDeployer.exe' /deploy
# 实机输入探针（12/12）
.\.venv\Scripts\python.exe scripts\run_live_probe.py
# 管理员端到端安装测试（需要管理员权限，会原地升级/卸载/重装 E:\IME\WeaselM1）
#   E:\IME\run_m2_install_test.cmd  →  logs\install-test-m2.json
```

- 实机备份：`logs/live-backup-before-rule-fix/`；升级测试备份：`logs/m2-install-test-backup/`。
- 安装器行为：新用户复制带修复的 preset；已有用户缺 `rime_ice.custom.yaml` 时写入、`custom_phrase.txt` 缺别名标记时追加（不覆盖用户自定义），随后 `WeaselDeployer /deploy`。
- 回滚：删除 `%APPDATA%\Rime\rime_ice.custom.yaml`，用备份覆盖 `custom_phrase.txt`，再次 `/deploy`。

## 约束

- 训练/评测数据仅来自 rime-ice 词典与自拟用例，**未采集任何用户输入**；rime-ice 词典及其派生模型的再分发受 M1 许可审计开放项约束（`../ime-m1/reports/M1-license-audit.md` D1–D6），当前仅内部使用。
- 未改动 Weasel / Rime 任何 C++ 源码；M2 修复为纯 Rime 配置，已应用到实机 `%APPDATA%\Rime` 并随 M2 安装包分发；模型尚未集成，候选生成/重排与界面的接线属于 M3。
- `rime-user/` 是 `%APPDATA%\Rime` 的离线副本（已排除 userdb），可整体重建，不属于交付物。
