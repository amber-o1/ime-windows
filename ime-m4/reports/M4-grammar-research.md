# M4 调研：Rime 语法模型（octagram）与外部句级语料

日期：2027-01-01
范围：语法模型能否在本项目现网 librime 上纯配置启用、候选模型离线实测效果、参数/许可/语料边界、实施建议。

## 1. 结论摘要

1. **技术可行性：无需改 Weasel / librime 源码**。现网 `rime.dll`（librime 1.19.1 官方插件构建）已编译 `plugins/octagram`（符号路径 `D:\a\librime\librime\plugins\octagram\src\{octagram.cc,gram_db.cc,grammar_module.cc}`）。只需在 `rime_ice.custom.yaml` 增 `grammar/language` 等配置、把 `<language>.gram` 放进 `%APPDATA%\Rime`，`WeaselDeployer /deploy` 后即生效；离线 `rime_dump.exe` 也解析同一份配置。
2. **评分机制**（源码 `refs/octagram.cc`、`refs/librime-src/src/rime/gear/{grammar.h,poet.cc,contextual_translation.cc}`）：配置 `grammar/language` 后，造句 `Poet::MakeSentence` 由动态规划切换为 BeamSearch，词得分 = `entry.weight + Query(context, word, is_rear)`；`Query` 在上文的 2–N 元字符表查搭配，取 `max(ln(count)+collocation_penalty, non_collocation_penalty)`（默认 `max_len=4,min=3,coll=-12,non=-12,weak=-24,rear=-18`）。`translator/contextual_suggestions: true` 另会用已上屏上文对候选做重排。
3. **实测：万象 LTS 模型效果显著且需要它的推荐参数**（eval-v2.1，M3=142/163）：
   - `wanxiang-lts-zh-hans.gram`（384 MB，CC-BY-4.0）：默认配置 148/163（11 修 4 退）→ 雾凇配方参数 + `max_homophones: 8` + `collocation_penalty: -18`：**156/163（0.9571）**，16 修 / 1 退（homo-45 签到→前导），132 条探针 top1 变化仅 2 条（正是新增的 2 条错拼别名）。
   - `zh-moqi.gram`（7.3 MB，GPL-3.0）：默认 144/163（v2，5 修 1 退），`collocation_penalty=-16` 145/163（v2，5 修 0 退）；eval-v2.1 叠加 M4 快速修正后 **149/163（0.9141）**，7 修 0 退，探针 top1 仅 2 条预期变化。
   - `zh-hans-t-essay-bgw-compact.gram`（39 MB，LGPL-3.0）：v2 上 141–143/163（4–7 修 / 3 退），**均不如前两者**。
   - **参数与模型强耦合**：rime-ice 官方语法配方（`max_homophones: 8` + 配方罚分）只有配万象模型才有效；把该配方套在 zh-moqi / baguwen 上会倒退到 122–127/163（18–21 条回归）。反之 wanxiang 用默认参数（`coll=-12` 等）只有 148，需要逐项调参。
4. **收益来源**：语法模型主要修 `long_sentence_ctx`（19 条同音长句），万象最佳配置修好 13 条（homo-03/09/12/16/18/19/20/29/34/37/43/47/48），长句失败从 19 条降到 6 条（另 1 条回归 homo-45）。这与 M2 的结论一致：不是靠"重排已有候选"，而是靠句级 n-gram 在**生成阶段**选对词。
5. **许可/体积**：万象 CC-BY-4.0 需署名、384 MB 不适合内置（当前安装包 24 MB），需作为**可选下载组件**；zh-moqi GPL-3.0 且仅 7.3 MB 可内置但收益只有万象的一半左右；八股文 compact 39 MB 收益更差。**三者语料来源均为网络抓取/开放互联网聚合，再分发合规性仍需法务确认**（同 M1 审计 D1–D6）。自训合规模型可行（工具链与语料见 §5），但按当前实测，自训小模型很难超过万象（其用了 48 GB 语料）。
6. **建议**（待用户定）：短期以**万象 LTS 作为可选组件**（主推荐，离线 156/163）+ 内置 `zh-moqi` 作为轻量回退（149/163）是收益/体积最优组合；同时启动许可意见确认；自训合规语料（维基/Tatoeba/UD/Gutenberg）作为二期。

## 2. 配置方法（纯配置）

`rime_ice.custom.yaml`（在 M3 基础上追加；与万象作者推荐 + 本机实测定参后的配置一致）：

```yaml
patch:
  # ... M2/M3 原有项
  "grammar/language": wanxiang-lts-zh-hans
  "grammar/collocation_max_length": 6
  "grammar/collocation_min_length": 2
  "grammar/collocation_penalty": -18
  "grammar/non_collocation_penalty": -6
  "grammar/weak_collocation_penalty": -100
  "grammar/rear_penalty": -18
  "translator/max_homophones": 8
  "translator/contextual_suggestions": false
```

模型文件放 `%APPDATA%\Rime\<language>.gram`（`language` = 文件名去 `.gram`）；重新部署即可。参数语义（`octagram.cc` 默认）：`collocation_max_length=4`、`collocation_min_length=3`、`collocation_penalty=-12`、`non_collocation_penalty=-12`、`weak_collocation_penalty=-24`、`rear_penalty=-18`；`collocation_min_length` 调小到 2 在 zh-moqi 上会大量误命中（137/163，8 退）。`max_homophones` 默认 1，调大（8）允许每个音节生成更多同音字候选供句级模型挑选——对万象有帮助，对 zh-moqi/baguwen 则是灾难。

## 3. 评测（eval-v2.1 为主，v2 为参）

评测集：`ime-m4/data/eval-v2.1.csv`（=eval-v2 修正 2 条噪声，见 `M4-quickfix-eval.md`）。参考：M3 配置在 v2.1 上 142/163（baseline 28/29、dev 60/67、test 82/96），M3 在 v2 上 140/163。脚本 `ime-m4/scripts/m4_eval.py`（叠加 `ime-m4/fix`，`--grammar` 追加配置键）；全量结果在 `reports/m4-eval-*.json`。

### 3.1 万象 wanxiang-lts-zh-hans（384 MB，sha256 f524299e…a742b）

| 变体 | 语法参数 | dev+test | 修 / 退 | 探针 top1 变 |
|---|---|---|---|---|
| wx-default | 仅 language（默认罚分） | 148/163 | 11 / 4 | 3 |
| wx-recipe | 配方罚分（-14/-6/-100/-18，maxlen 6 min 2） | 147/163 | 11 / 5 | 3 |
| wx-hom8 | language + max_homophones 8 | 151/163 | 14 / 4 | 3 |
| wx-c16 | language + coll -16 | 150/163 | 11 / 2 | 2 |
| wx-recipe-hom8 | 配方罚分 + hom8（雾凇官方配方） | 151/163 | 15 / 5 | 3 |
| wx-recipe-hom8-c16 | 配方 + hom8 + coll -16 | 154/163 | 15 / 2 | 3 |
| **wx-recipe-hom8-c18** | **配方 + hom8 + coll -18** | **156/163 (0.9571)** | **16 / 1** | **2** |
| wx-c17 / c19 / c20 | 同上，coll -17/-19/-20 | 156/163 | 16 / 1 | 2 |
| wx-non10 | c18 + non -10 | 155/163 | 16 / 2 | 2 |
| wx-hom8-c16-ms5 | hom8 + coll -16 + max_sentences 5 | 154/163 | 15 / 2 | 3 |

- 最佳 `wx-recipe-hom8-c18`：fixed 16 = 13 条 `long_sentence_ctx` + long-07 + 2 条 typo；regressed 1 = homo-45（`签到`→`前导`）。
- 探针（132 条）top1 变化 2 条 = `znogguo`→中国、`mingtianjia`→明天见；top5 内部变化 16 条且全部是组句残片（无意义候选），无正常词 top1 被改。
- 离线 dump 192 例约 8.5 s（同无语法 10.1 s 同量级，含进程启动/IO 波动）。

### 3.2 zh-moqi（rime-frost，7.3 MB，sha256 7b9a593c…d98ae9）

| 变体 | 参数 | 集合 | 分数 | 修 / 退 | 探针 top1 变 |
|---|---|---|---|---|---|
| B-moqi-neut | language（默认罚分） | v2 | 144/163 | 5 / 1 | 0 |
| I-moqi-col16 | coll -16 | v2 | 145/163 | 5 / 0 | 0 |
| M / P / Q / R | coll -15 / ms5 / maxlen6 / rear -14 | v2 | 144–145 | 5 / 0 | 0 |
| N / O | coll -17 / -18 | v2 | 143 / 141 | 3–1 / 0 | 0 |
| H | collocation_min_length 2 | v2 | 137/163 | 5 / 8 | 0 |
| gram-moqi（早期） | + homophones/homographs 7 + contextual | v2 | 122/163 | 3 / 21 | 2 |
| **fix-moqi-c16** | **M4 快速修正 + coll -16** | **v2.1** | **149/163 (0.9141)** | **7 / 0** | **2** |

- 修好的 5 条：homo-16/28/34/43/47；探针 top1 零变化（不含 typos 的 2 条）。

### 3.3 八股文 compact（zh-hans-t-essay-bgw-compact，39 MB，sha256 d3cb2438…b6aa7e）

v2 上：默认 142（6 修 3 退，探针 top1 1）；coll -14/-16/-18/-20 142/142/143/141（3 退）；non -8 143（7 修 3 退）；配方罚分 142（3 退）；+contextual 141；max_sentences 5 142。**全部有 3 条左右回归（homo-31/44/45 等），净收益弱于 zh-moqi，远弱于万象。**

### 3.4 结论性观察

- **模型语料规模决定上限**：万象（48 GB 语料，384 MB 模型）显著强于 zh-moqi（~7.5 亿字，7 MB）与八股文 compact（精简版，39 MB）。
- **词库-模型配套**：rime-ice 词频与模型的 n-gram 量纲差数个数量级时，参数不匹配会放大误判；万象官方配方参数 + rime-ice 词库恰好能工作（156），同一套参数给其他模型则大幅回退。
- 早期"把 max_homophones/max_homographs 设 7 + contextual_suggestions: true"的失败不是语法模型本身的问题，而是把万象专属展开参数套在语义不匹配的模型上；`contextual_suggestions` 用历史已上屏文本也会影响短输入排序（abbr2-17 `xx` 等）。
- 语法模型是"生成期"改动：它修复的是长句同音选词（19→6 条失败），因此不受 M2"重排零收益"的制约。

## 4. 延迟、内存与资源（待实机复测项）

- `GramDb` 通过 Darts `OpenReadOnly` 只读 mmap 打开（`refs/gram_db.cc`），模型体积主要影响**首次查表/冷页**与磁盘占用，不一次性全量读入。
- 离线 192 例 dump：无语法 10.1 s、zh-moqi 6.7 s、万象 8.5 s（同量级；受进程启动/磁盘缓存波动影响，不能当精确延迟结论）。
- 实机延迟（ETW `compose_e2e` / `commit_e2e` p50/p95）与 `WeaselServer` 常驻内存（WorkingSet/Private）部署后复测，见 `reports/M4-apply-report.md`。

## 5. 许可与外部句级语料

| 资产 | 体积 | 许可（仓库声明） | 语料来源 | 可用性判断 |
|---|---|---|---|---|
| `wanxiang-lts-zh-hans.gram`（amzxyz/RIME-LMDG release `LTS`） | 384 MB | CC-BY-4.0（署名） | 作者声明 32–48 GB 混合语料（百科/新闻/文学/问答/歌词等） | 需 CC-BY 署名；与 GPL-3.0 的兼容性/模型是否属衍生作品需法务判断；体积不适合内置 |
| `zh-moqi.gram`（gaboolic/rime-frost） | 7.3 MB | GPL-3.0 | MNBVC（33 TB 网页/知乎等爬取语料） | 与 GPL-3.0 工程兼容；语料权属不明，分发需法务确认 |
| `zh-hans-t-essay-bgw-compact.gram`（lotem/rime-octagram-data） | 39 MB（另 9.9 MB bgc-compact、197 MB bgw） | LGPL-3.0 | "开放互联网语料"自动精炼 | 许可最宽松，但收益最低 |
| 自训 `.gram` | 自控（~2–50 MB） | 取决于语料 | 见下 | 长期最干净，但需要语料与算力 |

自训工具链（均已核实存在）：
- `gaboolic/rime-build-grammar`：KenLM `lmplz -o 4` → arpa → `arpa.py`/`merge_ngram.py` → `build_grammar.windows.exe`（原为 MinGW 构建，可按 librime CI 重编）。
- `SiqYin/wugniu-gram`：纯 Python 构建器（字符 2–6 gram，Darts 双数组）。
- `JACKCHAN000/rime-corpus-processing`：Rust 语料清洗 + 2–6 gram 导出。

可考虑的外部句级语料（许可相对清晰）：中文维基百科 dump（CC BY-SA 4.0，署名+相同方式共享）、Tatoeba 中文句对（CC-BY 2.0 FR）、Universal Dependencies `zh_gsd`/`zh_gsdsimp`（CC BY-SA 4.0）、Project Gutenberg 中文（公有领域）。**不建议**：THUCNews / CLUECorpus / MNBVC（仅研究用途或条款不明）、OpenSubtitles（版权不明）。自训流程：清洗 → 分词（jieba/pkuseg）或字符切分 → n-gram 统计 → `build_grammar` → `rime_dump` 离线评测 → 调罚分 → 许可清单记录。预期：无法达到万象效果（48 GB 语料），但可作轻量合规回退。

## 6. 实施建议（供决策）

- **推荐组合**：
  1. 内置 `zh-moqi.gram`（7.3 MB）+ `collocation_penalty: -16`：离线 149/163（v2.1），安装包 +7 MB，无需联网下载；许可上可随 GPL-3.0 分发（但语料来源需法务确认）。
  2. 提供「万象语法模型」**可选下载组件**（384 MB，CC-BY-4.0 署名）：按 rime-ice 官方配方 + 本机实测 `collocation_penalty: -18`，离线 156/163；需在安装器/向导中说明下载、校验 sha256、可跳过；安装器不内置体积。
  3. 若无法接受社区模型语料风险：退回纯 M4 快速修正（144/163），同时启动二期自训（维基+Tatoeba+UD+Gutenberg）。
- **不要**把万象模型放进安装包内置；不要对非万象模型套用万象配方参数。
- 更新 `THIRD-PARTY-NOTICES.md`（如采用）：加模型来源、许可（CC-BY 4.0 署名 / GPL-3.0）、语料声明与不保证条款。

## 7. 待办 / 未完成

- 实机：万象配置已部署并验证（`M4-apply-report.md`：28 项实机探针、延迟、内存）；30 min soak 归属见 `M4-engineering.md`。
- 八股文 `bgw`（197 MB 非 compact）/`bgc`（28 MB）未测；其他模型未测。
- 自训合规模型（§5 语料 + 工具链）未开始，属 M4 二期。
- 万象模型 sha256 已记录 `f524299e…a742b`（383,997,996 B），与 gitee 镜像 lock 文件的旧 sha 不同（可能上游更新）。
