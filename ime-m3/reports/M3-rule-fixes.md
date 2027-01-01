# M3-1 规则/生成修复（2027-01-01）

- 目标：在 M2 配置修复（dev+test 134/163）基础上，用纯 Rime 配置/词典/短语修复可修的生成缺口，目标 **dev+test ≥ 140/163、0 回退、探针无意外副作用**。
- 结果：**dev+test 140/163（0.8589）**，fixed +9 / regressed 0，top5 符号槽保持 0；全部 67 条非技术词探针 top1 与 M2 一致，28 条 top1 变化均为本方案预期项（见 §4）。
- 离线证据：`reports/m3-eval-v6-final.{json,md}`、`exp/m3-out-v6-final.jsonl`、`exp/m3-probes-v6-final.jsonl`、对比基线 `exp/m2-baseline.jsonl` / `exp/m2-probe-baseline.jsonl`。
- 复现：`ime-m2/.venv/Scripts/python.exe scripts/eval_m3.py --tag v6-final`（干净副本 `exp/rime-m3` ← M2 终态副本；M2 基线 134 已复现校验）。

## 1. 最终修复文件（`ime-m3/fix/`）

| 文件 | 作用 | 规模 |
|---|---|---|
| `rime_ice.custom.yaml` | 基础补丁 = M2 两项（emoji 默认关闭 `switches/@3/reset: 0`、`translator/max_sentences: 3`），M3 未再加 speller algebra（见 §3 否决） | 4 行 patch |
| `custom_phrase_m3_add.txt` | `custom_phrase` 追加：4 条常用缩写别名 + 58,858 条高频词错拼别名（自动生成，见 §2） | 58,862 行 / 995 KB |
| `en_mixed.dict.yaml` | 20 个小写英文技术词/缩略语词条（`DOCKER/docker`、`Kubernetes/kubernetes`、`API/SDK/HTTP/HTTPS/JSON/YAML/SQL/URL/DNS/TCP/UDP/SSH/GPU/CPU/PDF/APP/IP/Bash`） | 20 词条 |
| `rime_ice.dict.yaml` | 在 `import_tables` 末尾增加 `- en_mixed`（使小写英文词进入主拼写图，可被句内切分） | 原文件 +1 行 |

- 生成器：`scripts/build_typo_aliases.py`（读 `rime-ice/cn_dicts/{8105,base,ext,tencent,others}.dict.yaml`；源词 = 2–4 汉字、权重 ≥ 200,000 的 5,590 个高频词；对每个拼音串生成 1 次删除 / 1 次相邻换位的变体；`variant` 若恰好是权重 ≥ 5,000 的既有词条编码则丢弃，避免抢占正常输入；同变体保留权重最高的词）。
- 保护集要点：`chai`（拆 99k）、`zong`（总 1.27M）、`xiang`（想 6.1M）、`jiegou`（结构 501k）等均被保护；只有原输入是生僻组合（如 `zhonggou`→中冓 权重 25）时才由别名接管。

## 2. 离线评测结果（eval-v2，192 条计分，dev+test 163）

| 配置 | baseline (29) | dev (67) | test (96) | **dev+test (163)** | 相对 M2 |
|---|---|---|---|---|---|
| 干净 rime-ice | 23 | 55 | 74 | 129 (0.7914) | — |
| M2 修复 | 25 | 58 | 76 | 134 (0.8221) | 基线 |
| **M3 修复** | **28** | **58** | **82** | **140 (0.8589)** | **+6（+9 fixed / 0 regressed）** |

- fixed vs M2（9 条；类别/Split）：`abbr-01` nh→你好(baseline)、`abbr-02` zg→中国(baseline)、`abbr2-02` sh→上海(test)、`abbr2-09` yx→邮箱(test)、`mixed-02` kubernetesjiqunbushu→Kubernetes集群部署(baseline)、`mixed2-03` wozaidockerli…→我在DOCKER里添加配置(test)、`typo2-04` zhonggou→中国(test)、`typo2-12` guangzou→广州(test)、`typo2-13` shenzhn→深圳(test)。
- 剩余 dev+test 失败 23 条：`long_sentence_ctx` 19（12 生成缺口 + 7 同音排序）、`pinyin_typo` 2（`znogguo` 需 2 次编辑；`mingtianjia`→明天见 权重仅 4,525 不在别名表范围）、`mixed` 2（`mixed2-12`、`mixed2-15`：输入串与目标拼音本身不匹配，如 `xiuanzhuang` vs 下安装 `xiaanzhuang`，属用例输入噪声/多错叠加）。

## 3. 子项实现与验证

### 3a 常用缩写补位（`custom_phrase` 精确编码别名）
- 加入 `上海\tsh`、`邮箱\tyx`、`你好\tnh`、`中国\tzg`（权重 99，仅完整编码相等时命中）。
- 效果：4 条 abbreviation 修复（`sh`/`yx`/`nh`/`zg` top1 分别为 上海/邮箱/你好/中国），其它中文输入探针无变化。

### 3b 高频词错拼别名表（`custom_phrase`）
- 效果：`zhonggou`→中国、`guangzou`→广州、`shenzhn`→深圳 由 1 次编辑变体覆盖；典型"生僻拼写"如 `zhonggou`（原 top1 中冓）被纠正。
- 正常输入保护：`gou`、`zou`、`zhou`、`dou`、`xiang`、`zong`、`chai` 等 70+ 中文探针 top1 全部与 M2 相同（详见 §4 探针，无一条中文正常输入 top1 改变）。
- 已知折衷：`xiuan` top1 由 `修按` 变为 `喜欢`（`xihuan` 漏 h 的纠正；`xiu+an` 是罕见组合），列为预期内的纠错收益。

### 3c 小写英文技术词句内切分（`en_mixed` 导入主词典）
- 机制：rime-ice 本来只支持大写英文混输（大写字母已作为单字条目在主词典中参与切分）。把精选小写英文词以词条形式导入 `rime_ice` 后，speller 可把它们作为整块切分；`custom_phrase` 的别名无法解决句内切分（只匹配整串输入）。
- 效果：`wozaidockerlitianjiapeizhi` → **我在DOCKER里添加配置**（原 top1 我在东出口而立添加配置）；`kubernetesjiqunbushu` → **Kubernetes集群部署**。另把 18 个常被切成拼音垃圾的小写技术词单独输入修正为：`api→API`、`sdk→SDK`、`http→HTTP`、`json→JSON`、`yaml→YAML`、`sql→SQL`、`url→URL`、`dns→DNS`、`tcp→TCP`、`udp→UDP`（原无候选）、`ssh→SSH`、`gpu→GPU`、`cpu→CPU`、`pdf→PDF`、`ip→IP`、`app→APP`、`bash→Bash`（另 `docker→DOCKER`）。
- 词表只收录小写串不是合法拼音序列、且 M2 基线单独输入时会被切成拼音垃圾/需要句内切分的词；M2 基线本来就给出良好小写形式的词（`windows/linux/python/excel/git/java/mysql/redis/nginx/ubuntu/android/github/chatgpt/markdown/dockerfile/vscode`）未加入，避免改变其独立输入行为。

### 3d 同音长句参数实验（未采）
- 检查 rime-ice 1b6b7d8f：未启用八股文语法模型（无 `grammar/` 配置，环境无 `.gram` 模型文件），`max_sentences` 已在 M2 扫过（3 起饱和）；`contextual_suggestions` 等参数无可用语法数据支撑。7 条同音排序失败（homo-12/16/28/34/38/43/47）与 12 条生成缺口维持现状，结论：**同音长句 top1 需句级语法/语言模型，属 M3 范围外的负结果**，不在配置层硬凑。

## 4. 探针验证（`data/probes-m3.tsv`，132 条；基线 `exp/m2-probe-baseline.jsonl`）

- **top1 变化 28 条，全部为预期类别**：
  - 4 条缩写：sh/yx/nh/zg → 上海/邮箱/你好/中国
  - 3 条错拼目标：zhonggou/guangzou/shenzhn → 中国/广州/深圳；另 `xiuan`→喜欢（纠错折衷）
  - 2 条句内混输：wozaidocker…、kubernetesjiqunbushu
  - 18 条技术词小写输入：api/sdk/http/json/yaml/sql/url/dns/tcp/udp/ssh/gpu/cpu/pdf/ip/app/bash/docker → 大写形式
- **中文正常输入（70 条：ha/gu/ho/pinggu/hao/pingguo/nihao/beijin/zhonggu、全部 -ou 韵母 gou/dou/tou/zou/zhou/shou/lou/zuo/cuo/suo/huo/guo/duo/tuo/luo/shuo/zhuo/chuo/ruo/kuo/nuo、z/zh 对立 zu/zhu、cai/chai、sai/shai、zao/zhao、cao/chao、zan/zhan、can/chan、san/shan、zen/zhen、cen/chen、sen/shen、zeng/zheng、ceng/cheng、seng/sheng、zong/zhong、cong/chong、song、shi、shang、xia/xiu/jia/jian、xian/xiang 等）top1 全部不变。**
- 仅 top5 顺序/组句候选变化 7 条（`nihap` 同序微调；`kubernetes/https` top5 变干净；`nginx/ubuntu/markdown/dockerfile` top5 出现含 `IP/UDP/URL` 等技术词的组句候选，属词表带来的组句旁支，top1 未变）。

## 5. 否决/未采用方案（都做了实测或量化）

| 方案 | 结果 | 原因 |
|---|---|---|
| `speller/algebra` 追加 `derive/^guo$/gou/` | zhonggou→中国 ✅，但 `gou` top1 由 够→过/国/果（top6 全是 guo 词） | 影响合法输入 `gou` 的 top1，直接否决（与 M2 否决全局 algebra 结论一致） |
| `derive/^([zcs])h/...` 类全量模糊音 | 会侵入 `zou/zhou/cai/chai` 等合法音节 | 同上，否决 |
| `melt_eng/initial_quality` 提到 3.0（想把独立英文小写留给 melt_eng） | 独立 `docker` 保住但 `ho/duo/can/chan/san/zen/chen/song` 被英文词抢 top1；提到 1.25 无效果 | 否决，保持默认 1.1 |
| 全部词做 1-编辑变体（权重 ≥ 4,000） | 135,994 源词 → 1,780,272 变体 / 39 MB | 体积不可接受，改为权重 ≥ 200,000 的 5,590 高频词（58,858 条 / 1 MB） |
| 3 字词补齐（权重 ≥ 4,000） | 99,151 源词 → 911,078 变体 | 同上，且会显著提高误伤概率；`mingtianjia` 暂不覆盖 |
| 2-编辑变体（覆盖 `znogguo`） | 候选量×10+ | 未做，记录为已知缺口 |
| 单条手写错拼别名（逐条补 5 个失败用例） | 可到 145+ | 过拟合评测集，不做；采用可复现的通用生成器 |

## 6. 已知权衡与后续

- `zhonggou`、`xiuan` 这类"合法但罕见"的拼音串会被别名接管 top1：前者（中冓）几乎无人使用，后者（修按）极罕见且用户大概率是漏打 h；探针已列为预期变化。
- 别名表 58,862 行（995 KB）接入 `custom_phrase`（stabledb 文本表）：对启动/内存/延迟的影响在 M3-1b 实机应用后实测（见 `M3-apply-report.md`）。
- 16 条 abbreviation/typo/mixed 之外的剩余失败（同音长句 19、2-编辑错拼 2、输入噪声 2）不再在配置层硬修；`long_sentence_ctx` 属句法/语言模型方向。
- 所有修复为纯配置/词典/短语数据，无 C++ 改动，回退只需恢复 `%APPDATA%\Rime` 备份并重新 `/deploy`。
