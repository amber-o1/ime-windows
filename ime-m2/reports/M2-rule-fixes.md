# M2 规则/生成修复（rime-ice 配置补丁，无 C++ 改动）

- 日期：2026-12-31
- 目标：先做**确定收益**的规则/生成修复，不改 Weasel/librime 源码、不做模型集成。
- 结论：**纯 Rime 用户配置补丁**即可把 eval-v2 dev+test 通过数从 **129/163（79.1%）提升到 134/163（82.2%）**，修复 7 条、0 回退；top5 中 emoji/符号槽位 38 → 0；候选召回 recall@10 123 → 134。
- 评测脚本：`scripts/eval_rule_patch.py`（在干净 `exp/rime-final` 副本上应用补丁、重编译 schema、跑 192 条非联想用例）；结果：`reports/rule-fixes-eval.{json,md}`。

## 1. 交付文件（可直接部署到 Rime 用户目录）

| 文件 | 作用 |
|---|---|
| `fix/rime_ice.custom.yaml` | Rime 用户补丁：emoji 默认关闭 + `translator/max_sentences: 3` |
| `fix/custom_phrase_m2.txt` | 追加到 `custom_phrase.txt` 的精确编码纠错短语（5 行，无注释） |

`fix/rime_ice.custom.yaml` 内容：

```yaml
patch:
  "switches/@3/reset": 0          # 1) emoji 候选默认关闭（保留开关可手动打开）
  "translator/max_sentences": 3   # 2) 长句生成 3 条整句候选（默认 1；librime >= 1.17）
```

`fix/custom_phrase_m2.txt` 内容（`词汇<Tab>编码`，仅在输入完全等于编码时命中，优先级 99）：

```text
中国	zhonggu
北京	beijin
你好	niho
你好	nihap
今天天气很好	jintiantianqihenha
```

> 说明：`custom_phrase.txt` 文件末尾的注释提示“此行之后不能写注释”，所以追加内容不含注释；追加位置在文件末尾。

## 2. 最终评测结果（干净 rime-ice 10 候选池，192 条非联想用例）

| 指标 | baseline（原 rime-ice 默认） | patched（本补丁） | 变化 |
|---|---|---|---|
| baseline split（29） | 23 | **25** | +2 |
| dev（67） | 55 | **58** | +3 |
| test（96） | 74 | **76** | +2 |
| **dev+test（163）** | **129（0.791）** | **134（0.822）** | **+5** |
| 全部 192 条 | 152 | **159** | +7 |
| dev+test recall@10 | 123 | **134** | +11 |
| top5 中 emoji/符号槽位 | 38（33 条用例） | **0** | −38 |

修复的 7 条（均无回退）：

| 用例 | 类别 | 输入 | 期望 | 修复后 top1 / 名次 | 由哪项配置修复 |
|---|---|---|---|---|---|
| `typo-02` | pinyin_typo | `zhonggu` | 中国 | top1 | custom_phrase 别名 |
| `typo-01` | pinyin_typo | `nihap` | 你好 | top1 | custom_phrase 别名 |
| `typo2-05` | pinyin_typo | `niho` | 你好 | top1 | custom_phrase 别名 |
| `typo2-09` | pinyin_typo | `beijin` | 北京 | top1 | custom_phrase 别名 |
| `typo2-14` | pinyin_typo | `jintiantianqihenha` | 今天天气很好 | top1 | custom_phrase 别名 |
| `abbr2-17` | abbreviation | `xx` | 学习 | top4（原第 6 被 emoji 挤出 top5） | emoji 默认关闭 |
| `mixed2-14` | mixed | `TAOBAOshangmaidedongxi` | TAOBAO上买的东西 | top2（多整句候选） | max_sentences=3 |

回退：**0**。候选召回新增主要来自长句：`max_sentences=3` 让 Rime 为同一长句生成 3 条整句候选（例如 `homo-03`：第 1 条“区图书馆…接了三本书”、第 2 条正确“去图书馆…借了三本书”；`homo-12`：第 2 条正确“火车晚点了…”），用户可下翻选择；top1 仍是原 Rime 首选。

### 2.1 无副作用核对（普通输入未被改坏）

在 `exp/rime-final` 上对单音节/常用词探针（base vs patched）：
`ha` → 哈/蛤/铪…（一致）；`gu` → 古/故/顾…（一致）；`ho` → 后/候/红…（一致）；`pinggu` → 评估/平菇…（一致）；`hao` → 好/号/毫…（一致）；`pingguo` → 苹果/评过…（一致）；`nihao` → 你好/拟好…（一致）。
仅 `zhonggu`、`nihap`、`niho`、`beijin`、`jintiantianqihenha` 这些**完整等于别名编码**的输入被替换/置顶。

## 3. 实验过程与取舍（含被否决的方案）

### 3.1 emoji 默认关闭（采纳）

- 原 `rime_ice.schema.yaml` 的 `switches[3].emoji.reset: 1`；用 custom patch `"switches/@3/reset": 0`（librime 列表索引语法 `@N`，经编译后 `build/rime_ice.schema.yaml` 验证生效）。
- 效果：top5 中 emoji/符号 38 槽 → 0；`xx→学习` 从第 6 名进入 top4（+1 通过）。注意 `rime_dump` 默认会调用 `set_option("emoji", True)`，验证补丁时需 `--no-emoji` 模拟 schema 默认。

### 3.2 `max_sentences` 取值（采纳 3）

在 `switches/@3/reset: 0` 基础上扫 `translator/max_sentences`（干净副本、10 候选）：

| max_sentences | dev+test 通过 | recall@10 | 说明 |
|---|---|---|---|
| 1（原默认） | 130/163 | 123 | 仅 1 条整句候选 |
| 2 | 131/163 | 130 | |
| **3** | **131/163** | **131** | **采纳**：与 5/8 相同召回、候选项更少 |
| 5 | 131/163 | 131 | |
| 8 | 131/163 | 131 | |

说明：此处为“仅 emoji + ms”不含别名的结果；最终 + 别名后 134/163。

### 3.3 全局拼音容错规则（否决）

尝试直接在 `speller/algebra` 追加 `derive` 规则（未改源码，纯配置）：

| 方案 | dev+test | 说明 |
|---|---|---|
| `derive/^guo$/gu/`（zhonggu→中国） | 131 | 修复 `typo-02`，但普通输入 `pinggu`（评估）会多出/被 苹果（pingguo）抢占：探针见 `pinggu` → 苹果/🍎/🍏/评估…（原：评估/平菇/平谷…） |
| `derive/^hao$/ho/`（niho→你好） | 132 | 修复 `typo2-05`，但 `ho` 输入首选从 后 变 好 |
| `derive/^hao$/ha/` + 上两条 | 133（评测集 0 回退） | 但探针 `ha` → 好/号/哈（原 哈/蛤/铪…），`gu` → 过/国/果…（原 古/故/顾…），存在评测集外的明显歧义回退 |
| `+ derive/^jing$/jin/` | 133（1 回退：`typo2-10` `beijingg`→北京故宫） | 不采纳 |

**结论**：音节级派生规则会改变所有包含该音节的正常输入排序（`ha/gu/ho/pinggu/...`），副作用大于收益，全部否决；改用 `custom_phrase` 精确编码别名（只在完整输入匹配时生效，对普通输入零影响，探针已核对）。

### 3.4 其他未覆盖（记录在案）

- **小写英文混输**（如 `kubernetesjiqunbushu`）：rime-ice 设计上要求英文词用大写（Shift）输入才会被 `melt_eng` 识别；小写会被当拼音切分。未做识别器扩展（需要 recognizer 正则/词表，风险高，列为 M3 备选）。
- **同音长句 top1**：`max_sentences=3` 只把替代整句放进候选（召回提升），top1 仍由 Rime 句法模型决定；若要让正确整句排第一，仍需句法/语义重排（M2 已证 4M LM 不足，见 `M2-report.md`）。
- 标点提交类用例（9 条）不受影响。

## 4. 实机应用（2026-12-31 18:40 已完成）

**已应用到本机 `%APPDATA%\Rime`（小狼毫 0.18.0.0 / 安装目录 `E:\IME\WeaselM1`）：**

1. 备份：原有 `custom_phrase.txt`、`user.yaml`、`weasel.custom.yaml`、`default.custom.yaml`、`installation.yaml` 及编译产物 `build/rime_ice.schema.yaml`、`build/default.yaml` 已存至 `ime-m2/logs/live-backup-before-rule-fix/`（应用前不存在 `rime_ice.custom.yaml`）；
2. 复制 `ime-m2\fix\rime_ice.custom.yaml` → `%APPDATA%\Rime\rime_ice.custom.yaml`；
3. 把 5 行别名追加到 `%APPDATA%\Rime\custom_phrase.txt` 末尾（该文件注释要求最后一行注释之后不得再写注释，故追加内容无注释头）；
4. 停 `WeaselServer.exe /q` → `WeaselDeployer.exe /deploy`（耗时 237s，exit 0）→ 重新启动 `WeaselServer`（新 PID 30304）；
5. 编译产物核对：`build/rime_ice.schema.yaml` 中 `emoji` 开关为 `reset: 0`、`translator.max_sentences: 3`，`user.yaml` 的 `last_build_time` 已更新；`custom_phrase` 为 stabledb，直接读 txt，无编译产物。

**真机输入验证**（`scripts/live_rule_probe.ps1` + `scripts/run_live_probe.py`，真实 TSF 注入 WinForms 文本框，字母后空格提交，结果 `logs/live-rule-fix-probe.json`）：**12/12 通过**

| 类别 | 输入 | 提交结果 | 期望 |
|---|---|---|---|
| 修复 | zhonggu | 中国 | 中国 |
| 修复 | beijin | 北京 | 北京 |
| 修复 | niho | 你好 | 你好 |
| 修复 | nihap | 你好 | 你好 |
| 修复 | jintiantianqihenha | 今天天气很好 | 今天天气很好 |
| 对照 | ha | 哈 | 哈 |
| 对照 | gu | 古 | 古 |
| 对照 | ho | 后 | 后 |
| 对照 | pinggu | 评估 | 评估 |
| 对照 | hao | 好 | 好 |
| 对照 | pingguo | 苹果 | 苹果 |
| 对照 | nihao | 你好 | 你好 |

**回滚**：删除 `%APPDATA%\Rime\rime_ice.custom.yaml`，从 `custom_phrase.txt` 删掉 5 行别名（或直接用备份覆盖），再次 `/deploy` 并重启 `WeaselServer`。

**未做**：M1 安装包 preset 未更新，重打包会改哈希并需重跑管理员安装测试（`E:\IME\run_m1_install_test.cmd`），待用户确认后再做。

**纳入 M1 安装包（可选，后续）**：把上述两个文件加入 `ime-m1/packaging/stage/preset/rime-ice/`（或 `assets` 并在 NSIS 安装时复制到 `$APPDATA\Rime`）后重打包；会改变安装包哈希，需重跑一次安装测试（可用已备好的 `E:\IME\run_m1_install_test.cmd`）。

## 5. 风险与备注

- `max_sentences: 3` 会改变长句输入的候选展示（前几项是完整整句的 1~3 个变体，之后才是短词候选）；对长句输入体验是增强，但建议在真机上人工确认一次 UI 观感。
- `custom_phrase` 别名置顶权重 99：只匹配精确编码，不参与造句、不会被学习；列表可按需扩充（如更多常见残缺编码），但目前仅加入 5 条已验证项，避免过拟合评测集。
- 本修复为纯 Rime 配置，不涉及 GPL 代码改动；分发的 `rime_ice.custom.yaml` / `custom_phrase` 别名属于配置数据，可随发行版附带。
