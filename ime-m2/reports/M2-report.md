# M2 报告：离线数据与轻量重排模型（ime-windows 0.18.0.0-m2）

- 日期：2026-12-31（离线评测与规则修复）；2027-01-01（实机应用与 M2 发行版）
- 范围：A 轨（Rime / Weasel，GPL-3.0）M2：评测集 v2、离线候选导出、4M / 31.5M 级字符语言模型、ONNX 导出与 CPU 延迟基准、离线解码原型、规则/生成修复及其实机应用与发行版打包；**不改 Weasel/Rime C++ 源码**。
- 环境：Windows 11，i7-13650HX（14C/20T），RTX 4060 8GB（未用），CPU torch 2.16.0、onnxruntime 1.32.0、onnx 1.24.0、pypinyin 0.56.0，Python 3.13.14（`ime-m2/.venv`）。

## 0. 结论摘要

| 项目 | 结果 |
|---|---|
| M2-1 候选导出器 | ✅ `rime_dump.exe`（C++ / rime.dll 1.19.1 / rime-ice 离线目录），192 例候选一次导出约 3s，可复现 Rime 候选与上屏文本 |
| M2-2 评测集 v2 | ✅ 203 条（32 基线 + 171 新增；dev 69 / test 102）；规则基线 `emoji_filter` 在 dev+test 130/163（+1 vs Rime），top5 中 emoji/符号 38 槽 → 0 |
| M2-3 模型 | ✅ 4M（3,988,656 参数）与 31.3M（31,310,208 参数）字符级 LM 训练完成，ONNX fp32 + 动态 int8 导出并校验数值一致（4M max_abs_diff 1.9e-5；31M 5.7e-5） |
| M2-4 离线评测 | ⚠️ **纯 LM 重排无净收益**：4M dev+test 130/163（0 fixed/0 regressed），31M 129/163（1 fixed/2 regressed）；`emoji_filter` 的规则收益是当前唯一确定的增量 |
| M2-4 延迟（M3 门槛②初判） | ✅ 4M 同步预算可行（8t B10×L8 p95 4.31ms / B20×L16 p95 11.29ms；1t 最坏 41.26ms 超 30ms）；❌ 31M 同步不可行（1t B10×L8 p95 71.9ms、8t 21.3ms）→ 必须异步 |
| 离线解码原型 | ❌ 4M LM 驱动的词典格 n-best 解码 2/57（Rime 37/57）；n-best 覆盖期望仅 6/57。仅词典语料训练的字符 LM 无法替代 Rime 句法模型 |
| M2 规则/生成修复 | ✅ 纯 Rime 配置：emoji 默认关闭 + `max_sentences: 3` + 5 条精确编码别名；dev+test **129 → 134/163（0.822）**，fixed 7 / regressed 0，top5 符号槽 38→0 |
| M2 实机与发行版 | ✅ 已应用到 `%APPDATA%\Rime`（探针 12/12）；`ime-windows-0.18.0.0-m2-setup.exe` 23,535,361 B sha256 `65243399…cb272`；管理员端到端安装测试 **41/41**（见 §7、`M2-release.md`） |
| 总体判定 | **M2 基础设施与延迟门槛达成；神经重排准确率目标未达成（负结果），改以规则/生成修复取得 +5 确定收益并已交付实机与发行版**。M3 若继续神经重排，必须先解决训练数据（真实句级中文语料）或改用更强句式结构 |

## 1. 数据集与评测集 v2

文件：`data/eval-v2.csv`（203 条，`id,category,context_before,pinyin_input,expected,assertion,split,source`）。

| 类别 | 条数 | 说明 |
|---|---|---|
| short_ambiguous | 6 | 基线短词（基线 split） |
| abbreviation | 20 | 含 M0 基线 `nh/zg/wm`（wm 去重后）及新 17 条 |
| long_sentence | 7 | 基线长句（6 对 1 错：真机→真迹） |
| long_sentence_ctx | 50 | 新增：pypinyin 生成拼音的日常/工作/技术长句 |
| pinyin_typo | 33 | 缺字、错序、多字、不完整拼音 |
| proper_noun | 23 | 人名/地名/品牌 |
| idiom | 22 | 成语 |
| mixed | 20 | 中英混输（英文词用大写以触发 Rime 英文识别） |
| punctuation | 9 | 末尾标点上屏（用 `commit_text` 判定） |
| association | 11 | 上下文联想（仅保留在 CSV，需真机 UI，本轮不参与离线评分） |
| stability | 2 | 基线稳定性用例 |

- 划分：`baseline`（原 32 条，独立报表）、`dev`（69）、`test`（102，仅用于最终汇报；超参、规则阈值均在 dev 选）。
- 数据来源：全部自拟或由 rime-ice 词典/拼音工具生成，**无用户数据**；许可风险沿用 M1 审计（`../ime-m1/reports/M1-license-audit.md`）。

### 1.1 离线候选导出（M2-1）

- 工具：`tools/rime_dump.cpp` + `tools/build_rime_dump.cmd`，链接 `rime.lib`（librime 1.19.1 官方预编译）并加载 `rime-user/`（`%APPDATA%\Rime` 离线副本，排除 userdb）。
- 输入：每条用例纯 ASCII 拼音；逐字符 `process_key`（含 release mask），取 2 页（page_size 5 → 10 候选）+ `preedit` + `commit_preview` + `commit_text`。
- 证据：`data/eval-v2-candidates.jsonl`（192 行）；基线 32 条单页/两页导出见 `data/baseline32-candidates*.jsonl`。
- 与 M0 真机基线的差异说明：离线副本**没有 M0 学习产生的 userdb**，`nh` 的“你好”、`zg` 的“中国”从真机上的 top5 内退到第 10/第 7 位；标点用例靠 `commit_text` 命中（9/9）。这是干净配置下的可复现基线，不与 M0 真机分数直接相加。

### 1.2 Rime 基线（clean rime-ice，10 候选池）

文件：`reports/baseline-eval-v2.{json,md}`。

| split | n | pass | pass_rate | recall@10 |
|---|---|---|---|---|
| baseline | 29（不含 3 条联想） | 23 | 0.793 | 0.862 |
| dev | 67 | 55 | 0.821 | 0.791 |
| test | 96 | 74 | 0.771 | 0.729 |
| dev+test | 163（含标点 8） | 129 | 0.791 | 123/163→0.755 |

**失败归因（dev+test，非标点 155 条）**：

- Rime top1 命中 121/155；
- 期望在候选池 top10（recall@10）123/155；
- **生成缺口 = 155 − 123 = 32 条**（候选池根本不含正确答案，重排无解）：`long_sentence_ctx` 19 条（同音字/句内选词，如 区/去、做的/做得、终端/中断、半到/搬到）、`mixed` 4 条、`pinyin_typo` 8 条（如 `zhonggu` 池内无“中国”）、`abbreviation` 1 条等；
- **排序缺口 = 123 − 121 = 2 条**：`typo2-13`（`shenzhn`→深圳，rank 7）、`abbr2-17`（`xx`→学习，rank 6）；另有 `abbr-01`（`nh`→你好，rank 10）在 baseline split。

结论：**当前基线的主要矛盾是候选生成而不是排序**；纯 rerank 的理论上限只有 ~2/155（dev+test）。

## 2. 轻量语言模型（M2-3）

### 2.1 训练语料

- 来源：`cn_dicts/{base,ext,tencent,8105,41448,others}.dict.yaml`，去重后 **1,902,776 条唯一词**；
- 过滤：仅允许 CJK/字母/数字、长度 ≤24、字符在词表内 → **1,863,397 条训练词条**（`data/lm_train.txt`，31MB）；
- 词表：按加权字频取 top 8000 字符 + 4 个特殊 token（`data/lm_vocab.json`，8004）；
- 采样：按 `sqrt(rime weight)` 加权（rime-ice 的 base 高频词权重多被截断在 ~50 万、tencent 全为 100，频率区分度天然弱——这是后面 LM 排序能力弱的主因之一）。

### 2.2 模型结构与训练

| 配置 | 4M | 31.5M（实际 31.31M） |
|---|---|---|
| d_model / layers / heads / d_ff | 216 / 4 / 4 / 864 | 512 / 9 / 8 / 1920 |
| 参数量（tied embedding） | **3,988,656** | **31,310,208** |
| 训练步数 / batch / lr | 1400 / 256 / 3e-3（cosine+warmup） | 400 / 128 / 1e-3 |
| 训练耗时（CPU） | ~5.2 分钟（4.5 step/s） | ~5.0 分钟（1.3 step/s） |
| 最终 batch loss / val CE | 5.14 / 3.70 | 7.15 / 4.50（**明显欠训练**） |
| ONNX fp32（含外部 .data） | 0.36MB + 15.95MB | 0.79MB + 125.24MB |
| ONNX 动态 int8 | 4.37MB | 32.25MB |
| PyTorch↔ORT max abs diff | 1.9e-5 | 5.7e-5 |
| int8 相对 fp32 logits max diff | 0.29 | 0.96 |

> 31.5M 因 CPU 预算只训了 400 步（4M 约 2.87M 样本 vs 31M 约 51k 样本），准确率仅供下限参考，延迟数据有效。

### 2.3 重排规则与超参

`emoji_filter`：按 Unicode 类别/emoji 区段过滤候选，保持 Rime 原序。
LM 重排（`eval_rerank.py`）：先过滤符号；对 `preedit` 音节数 ≥2 的用例只允许字符数 ≥ 音节数的候选参与重排（覆盖守卫，避免单字候选抢占 top1），其余候选保持原相对顺序排在其后；分数 `logP_total / n_tokens^alpha + lambda * (-log2(orig_rank+1))`，`alpha∈{0.5,1.0}`、`lambda∈{0,0.5,1,1.5,2,3,4}` 仅在 dev 上选。

## 3. 离线评测结果（M2-4）

文件：`reports/rerank-eval.{json,md}`。

| split | rime | emoji_filter | lm_4m | lm_31m |
|---|---|---|---|---|
| baseline (29) | 23 (0.793) | 23 | 23 | 23 |
| dev (67) | 55 (0.821) | 56 (0.836) | 56 | 55 |
| test (96) | 74 (0.771) | 74 | 74 | 74 |
| **dev+test (163)** | **129 (0.791)** | **130 (0.798)** | **130** | **129** |

- 选中超参：`lm_4m` alpha=0.5, lam=4；`lm_31m` alpha=0.5, lam=4。
- `emoji_filter`：**+1**（dev `abbr2-17` `xx`→学习由第 6 位进 top5）；top5 中 emoji/符号槽位 **38 → 0**（涉及 33 条用例；如 `nihao` 的 👋、`zhongguo` 的 🇨🇳、`xiexie` 的 🙏、`shurufa` 的 📖/📚）。
- `lm_4m`：0 fixed / 0 regressed —— 与 `emoji_filter` 等价；覆盖守卫挡住了单字候选，但 LM 在可用候选之间没能做出比 Rime 更好的选择。
- `lm_31m`：1 fixed（baseline `abbr-02` `zg`→中国）/ 2 regressed（`short-05` 谢谢、`abbr2-04`），净 −1（欠训练）。
- 负结果原因：① 训练语料是词表而非句子，模型只学到词内字搭配与粗字频，学不到真实词频（rime-ice 权重饱和/统一）；② 候选池的排序已由 Rime 的词典权重决定，没有额外上下文或真实频率信号可超越；③ 生成缺口（32 条）重排数学上不可能修复。

### 3.1 离线解码原型（探索性，负结果）

文件：`reports/neural-decoder-proto.{json,md}`、`scripts/neural_decoder_proto.py`。

- 做法：用 rime-ice 词典构造拼音→词格（776,497 个键、每键 top-16），以 4M LM 做增量打分 + 词权先验，beam=4 生成 n-best 整句。
- 结果（57 条长句：dev/test 的 50 条 + baseline 7 条）：Rime top1 37/57；解码器 top1 **2/57**（alpha∈{0,0.02,0.05,0.1} 均为 2）；n-best 含期望最多 6/57。
- 原因：字符 LM 只在词典词条上训练，长句属于分布外；词权在单字/词之间尺度不可比；beam 搜索被 LM 低质量打断。结论：**该原型不进入后续集成**；若要走神经句法解码，需要句级中文语料或更强句法先验。

## 4. CPU 延迟基准与 M3 门槛②初判

文件：`reports/latency-onnx.{json,md}`（ort 1.32.0，CPU，warmup 25 + 80 trials，forward 计时；softmax/排序开销 <0.1ms）。场景 `B×L` = 候选批大小 × token 长度（含 BOS/EOS）。

| 模型 | 场景 | 线程 | p50 (ms) | p95 (ms) |
|---|---|---|---|---|
| 4M fp32 | B10×L8（典型短词 10 候选） | 8 | 3.63 | **4.31** |
| 4M fp32 | B20×L16（20 候选长词） | 8 | 9.50 | **11.29** |
| 4M fp32 | B10×L8 | 1 | 6.61 | 10.17 |
| 4M fp32 | B20×L16 | 1 | 26.79 | **41.26** |
| 4M int8 | B10×L8 | 8 | 3.02 | 4.20 |
| 4M int8 | B20×L16 | 8 | 8.55 | 10.03 |
| 31M fp32 | B10×L8 | 8 | 18.35 | 21.27 |
| 31M fp32 | B10×L8 | 1 | 52.26 | **71.88** |
| 31M fp32 | B10×L16 | 1 | 102.23 | 123.14 |
| 31M fp32 | B20×L16 | 1 | 203.01 | 242.59 |
| 31M int8 | B10×L8 | 8 | 14.59 | 16.04 |
| 31M int8 | B10×L8 | 1 | 27.79 | 52.16 |

与 M0 基线对照：M0 真机 `key→candidate_update` p50 4.33ms / p95 21.35ms（含同步 IPC、TSF 编辑会话）；测量协议目标“候选更新 p95 ≤ 50ms（i5 级）/ 神经刷新 p95 ≤ 80ms”。

**门槛②初判**：

- **4M 同步可行性：条件通过**。8 线程（onnxruntime 默认 intra-op）下典型 10 候选×短词 p95 4.31ms，即使 20 候选×16 token 也仅 11.29ms，叠加现有 p95 21.35ms 后仍在 50ms 内；若运行时被限制为 1 线程，20×16 场景 p95 41.26ms 会把端到端推过 50ms，集成时须确认线程池可用或限制候选数/长度。
- **31M 同步可行性：不通过**。1 线程 B10×L8 p95 71.9ms；8 线程仍 21.3ms 且长候选 B20×L16 68.2ms，叠加基线后超过 80ms 目标 → 维持“异步二遍更新”（需改 WeaselIPC/Server/TSF，M3 预留 1–2 周）。
- **但**：当前模型准确率增益为 0，**延迟预算通过不等于值得集成**；M3 不应仅为“能同步跑”而接入模型。

## 5. 判定与 M3 建议

1. **M2 达成度**：工具链、数据集、两类规模模型、ONNX 与延迟证据、门槛②初判均完成；**准确率提升目标未达成**（负结果已归档）。
2. **M3 若继续神经重排**：先补句级训练数据（需许可清晰的公开/授权语料，或自建句库）并重训 4M；在此之前不要动 Weasel 源码。31M 只适合异步路径，作为二期。
3. **可立即进入 M3 的确定收益**：
   - `emoji_filter` 规则（38 槽清零、+1 通过）——纯确定性规则，建议作为候选过滤规则先落（改 Rime schema/lua 或 Weasel 侧过滤，改动极小）；
   - 生成缺口修复：不完整拼音纠错（`zhonggu→中国`）、英文词保留（`kubernetes…`）、同音句 n-best 生成——这些是当前 32 条 dev+test 失败的主因（32/34）；
   - 结果证明“纯 rerank”无法解决这些失败，M3 规划时应避免只做重排。
4. **许可**：`data/lm_train.txt` 与模型权重派生自 rime-ice（GPL-3.0 + M1 审计 D1–D6），**仅限内部评估**，对外分发前需另行法务复核。

## 6. 产物清单

- 数据：`data/eval-v2.csv`、`data/eval-v2-candidates.jsonl`、`data/lm_train.txt`、`data/lm_vocab.json`
- 模型：`models/lm_4m.pt/.onnx/.onnx.data/_int8.onnx`、`models/lm_31m.pt/.onnx/.onnx.data/_int8.onnx`
- 报告：`reports/baseline-eval-v2.{json,md}`、`reports/rerank-eval.{json,md}`、`reports/latency-onnx.{json,md}`、`reports/neural-decoder-proto.{json,md}`、本报告
- 脚本与工具：`scripts/*.py`、`tools/rime_dump.cpp` 等（见 `README.md`）

## 7. M2 发行版与实机验收（2027-01-01）

详见 `M2-release.md` 与 `M2-rule-fixes.md` §4。要点：

- **规则/生成修复**（`fix/rime_ice.custom.yaml` + `fix/custom_phrase_m2.txt`）：
  - 离线（干净副本重编译）：dev+test 129 → **134/163**，baseline 23→25，dev 55→58，test 74→76，fixed 7（abbr2-17、mixed2-14、typo-01、typo-02、typo2-05、typo2-09、typo2-14），regressed 0，recall@10 123→134，top5 符号槽 38→0；全局 algebra 方案因误伤普通输入（ha/gu/ho/pinggu 等）已否决。
  - 实机应用：备份 `logs/live-backup-before-rule-fix/` → 写入 `%APPDATA%\Rime` → `WeaselDeployer /deploy` 237s exit 0 → 编译产物核对 `reset: 0` / `max_sentences: 3` → 实机探针（`scripts/live_rule_probe.ps1`）**12/12**。
- **M2 安装包**：`packaging/`（自 M1 脚本派生）→ `dist/ime-windows-0.18.0.0-m2-setup.exe` 23,535,361 B，sha256 `65243399abd2b47a1ec472c5be09a923341e8b3f5ff01e827c64b78acd7cb272`，payload 246 文件 / 84.5 MB（较 M1 +3 文件：`preset/rime-ice/rime_ice.custom.yaml`、`preset/m2-fix/{rime_ice.custom.yaml,custom_phrase_m2.txt}`；preset 的 `custom_phrase.txt` 已内置 5 别名）。
  - 安装行为：新用户复制带修复的 preset；已有用户幂等应用（缺 yaml 才写入、短语缺 `jintiantianqihenha` 标记才追加，不覆盖用户自定义），随后部署；`install-log.txt` 新增 `m2_custom_yaml` / `m2_custom_phrase`。
- **管理员端到端测试**（`scripts/install_test_m2.ps1`，入口 `E:\IME\run_m2_install_test.cmd`）：**41/41 通过**（`logs/install-test-m2.json`）。流程：模拟 M1 旧用户（移除 yaml、恢复 1708B 原始短语）→ 静默安装（原地升级 `E:\IME\WeaselM1`，17.2s，`m2_custom_yaml=installed`、`m2_custom_phrase=appended`，用户短语 1800 B 无 BOM、5 别名各 1 次，编译产物生效）→ 静默卸载（保留用户修复文件）→ 重装（8.8s，幂等 `skipped_existing`/`present`，仍 1800 B）→ 实机探针 **12/12**。
- **遗留/未做**：模型未集成（M3 再议）；小写英文混输识别与同音长句 top1 重排未做；M2 分支归档在本地 `m2-offline`，尚未推送远端 fork（需新 PAT）；`E:\IME\WeaselM1` 已由 M2 安装包原地升级为 `0.18.0.0-m2`。
