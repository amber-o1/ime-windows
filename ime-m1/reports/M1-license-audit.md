# M1 许可证与数据来源合规清单（ime-windows 0.18.0.0-m1）

- 日期：2026-12-31
- 对象：`ime-m1/dist/ime-windows-0.18.0.0-m1-setup.exe`（23,531,277 bytes，sha256 `d0cb8d633b339008d911d2d517d32807895b4b53c56d64d3cd3637807a65fb52`）及其 payload（243 个文件，84.5MB，其中 rime-ice 预设 166 个文件 / 51.5MB）。
- 性质：工程侧合规盘点与风险提示，**不构成法律意见**；公开发行前需法务复核本清单第 4 节的开放项。

## 1. 随包组件与许可证

| 组件 | 版本 / 来源 | 许可证 | 随包文件 | 已采取的合规动作 |
|---|---|---|---|---|
| Weasel | `rime/weasel@2fa60f0a` + 本地 ETW 埋点补丁（`include/WeaselTrace.h` 等 7 个文件，默认关闭） | GPL-3.0 | `WeaselServer.exe` `WeaselDeployer.exe` `WeaselSetup.exe` `weasel.dll` `weaselx64.dll` `Win32\*` 等 | 附 `LICENSE.txt`（GPL-3.0 全文）；源码地址与本地补丁说明见 `THIRD-PARTY-NOTICES.md` |
| librime | 1.19.1 官方预编译（x64/x86） | BSD-3-Clause | `rime.dll` | 附 `licenses/librime-BSD-3-Clause.txt` |
| librime-lua / octagram / predict | `bebfd62` / `57d18b9` / `920bd41`（编入 rime.dll） | BSD-3-Clause（GitHub API 核实） | 无独立文件 | 在 `THIRD-PARTY-NOTICES.md` 列名并指向源码 |
| rime-ice | `iDvel/rime-ice@1b6b7d8f` | GPL-3.0-only | `preset\rime-ice\*`（166 文件） | 附 `licenses/rime-ice-GPL-3.0.txt`；说明为首次安装复制到 `%APPDATA%\Rime` |
| rime-essay | `rime/rime-essay` master 快照（M0 引导数据） | LGPL-3.0 | `data\essay.txt` | 附 `licenses/rime-essay-LGPL-3.0.txt` |
| OpenCC 数据 | 1.4.2 数据文件（.ocd2/.json） | Apache-2.0 | `data\opencc\*`（48 文件） | 附 `licenses/OpenCC-Apache-2.0.txt`，未修改数据文件 |
| Boost | 1.84.0 静态链接 | BSL-1.0 | 无独立文件 | 附 `licenses/Boost-BSL-1.0.txt` |
| WinSparkle | `vslavik/winsparkle`（MIT） | MIT | `WinSparkle.dll` | 附 `licenses/WinSparkle-MIT.txt` |
| 7-Zip | 官方二进制 | LGPL-2.1+ with unRAR restriction | `7z.exe` `7z.dll` | 附 `licenses/7-Zip-LGPL.txt`；独立 DLL 可替换 |
| curl | 官方二进制 | curl license（MIT/X 派生） | `curl.exe` `curl-ca-bundle.crt` | 附 `licenses/curl.txt` |

librime 静态内含但未单独分发的库：glog（BSD-3）、LevelDB（BSD-3）、marisa-trie（BSD-2 / LGPL-2.1 双许可）、yaml-cpp（MIT）、OpenCC（Apache-2.0）、Lua（MIT）、Boost（BSL-1.0）、googletest（BSD-3，仅测试）。已在 `THIRD-PARTY-NOTICES.md` 列出，未附全文（可从上游获取）。

许可证全文随安装包安装到 `<安装目录>\licenses\`（8 个文件，SHA-256 摘要如下）：

| 文件 | 字节 | sha256 前 16 位 |
|---|---|---|
| `7-Zip-LGPL.txt` | 6031 | `3a9a7bca133a8af4` |
| `Boost-BSL-1.0.txt` | 1361 | `beb8e42e9d6b4284` |
| `OpenCC-Apache-2.0.txt` | 9221 | `d4d265b6ef2cfd0f` |
| `WinSparkle-MIT.txt` | 1100 | `ff2e85047b2b5dfb` |
| `curl.txt` | 1110 | `1b3254d53d27ef61` |
| `librime-BSD-3-Clause.txt` | 1543 | `44c39955377bb15d` |
| `rime-essay-LGPL-3.0.txt` | 7651 | `da7eabb7bafdf7d3` |
| `rime-ice-GPL-3.0.txt` | 35149 | `3972dc9744f6499f` |

## 2. rime-ice 词库数据来源与许可（上游 `others/docs/Credits.md`）

| 数据 | 来源 | 上游标注 | 公开再分发风险 |
|---|---|---|---|
| 通用规范汉字表（8105 字） | 教育部 / `iDvel/The-Table-of-General-Standard-Chinese-Characters` | 政府公开标准 | 低（标准文本通常不主张版权，但需避免暗示官方背书） |
| Unihan 字库（4 万字） | Unicode Consortium | Unicode License v3 | 低（需保留版权与许可声明，属宽松许可） |
| 现代汉语常用词表 | 国家语言文字工作委员会 | 公开词表 | 中（词表汇编的版权/使用条款未明确） |
| 华宇野风词库 | 野风（thunisoft 论坛帖） | 上游标注 Public Domain | 中（Public Domain 声明来源为论坛帖，证据较弱） |
| 简化字八股文 | `rime/rime-essay-simp` | LGPL-3.0 | 低（兼容 GPL，需附许可） |
| THUOCL 清华词库 | THUNLP | MIT | 低（需保留版权声明/署名） |
| 腾讯词向量整理词表（`cn_dicts/tencent.dict.yaml` 等） | Tencent AI Lab，@Huandeep 整理 | 上游标注 CC BY 3.0 | **中高**：需核实腾讯词向量原始下载条款是否允许再分发衍生词表，并保留 CC BY 署名 |
| melt_eng | @tumuyan `rime-melt` | Apache-2.0 | 低（需保留许可与 NOTICE） |
| 部件拆字方案 | @mirtlecn `rime-radical-pinyin` | GPL-3.0 | 低（GPL 兼容） |
| melt.lua 长词优先 | @tumuyan | Apache-2.0 | 低 |
| unicode.lua | @shewer | MIT | 低 |
| number.lua 数字/大写 | @98wubi | LGPL-3.0 | 低 |

rime-ice 仓库整体以 **GPL-3.0-only** 发布；其词库是上述多来源汇编。GPL 只覆盖汇编作品的著作权，**不能自动覆盖原始数据来源的授权条件**。因此：

- 内部测试 / 授权评估用途：风险可控，本 M1 继续分发 `preset/rime-ice` 全量预设。
- 公开对外发行前：必须完成下方第 4 节 D1–D3 的复核或裁剪。

## 3. 本次发行版的具体义务映射

| 义务 | 触发组件 | 本包状态 |
|---|---|---|
| 分发二进制须提供对应源码（GPL-3.0 §6） | Weasel、rime-ice | Weasel 源码：公开 fork `https://github.com/amber-o1/ime-windows` 分支 `m1-baseline`；rime-ice：`upstream/rime-ice@1b6b7d8f` + 上游仓库；`THIRD-PARTY-NOTICES.md` 已写明地址与补丁清单 |
| 保留版权声明与 GPL 全文 | Weasel、rime-ice | 已随包（`LICENSE.txt`、`licenses/rime-ice-GPL-3.0.txt`） |
| LGPL-3.0 数据文件分发 | rime-essay | 已附 `licenses/rime-essay-LGPL-3.0.txt`，文件未修改 |
| Apache-2.0 保留许可与变更说明 | OpenCC 数据、melt_eng、melt.lua | 已附许可全文；未修改数据；变更说明：无 |
| BSD/MIT/BSL 保留版权与许可文本 | librime、Boost、WinSparkle、lua 插件、curl、THUOCL 等 | 主要组件全文随包；静态链接的次要库在 NOTICES 列名并给出来源 URL |
| 7-Zip unRAR restriction 声明 | 7-Zip | 已附完整 `7-Zip-LGPL.txt` |
| 不得暗示原作者背书 | GPL/BSD/MIT | `README.txt` 与 `THIRD-PARTY-NOTICES.md` 已注明“基于 Rime/Weasel / 雾凇拼音”，发布者标为 ime-windows |

## 4. 公开分发前必须关闭的开放项

- **D1（高）腾讯词向量授权复核**：向法务确认腾讯词向量（CC BY 3.0 标注）是否允许再分发 `tencent.dict.yaml` 等衍生词表；若不允，公开版需移除/替换该词库（可保留 base/ext 等其它来源，并在 `preset` 构建脚本增加排除开关）。
- **D2（中）华宇野风词库 / 现代汉语常用词表来源留证**：保存上游来源页/声明截图或邮件确认；无法确认时公开版改用可追溯来源词库。
- **D3（中）rime-ice 汇编整体的 GPL-3.0-only 兼容性**：确认与各来源许可不冲突；对仅保留在内部发行版的部分在 NOTICES 中注明“内部评估版，非公开发行”。
- **D4（中）源码对外可得**：已推送 Weasel 本地补丁（ETW 埋点）+ 安装脚本到公开 fork `amber-o1/ime-windows` 分支 `m1-baseline`；公开发行前建议在此基础上打 tag 并附上对应安装包的源码说明（本轮已闭环推送，tag 建议随正式版本打）。
- **D5（低）次要静态库全文**：若要更严格满足 BSD/MIT 的“随分发保留声明”，可在 `licenses/` 追加 glog/LevelDB/marisa-trie/yaml-cpp/Lua 的版权文本（当前仅列名+URL）。
- **D6（低）Unicode License v3 声明**：建议在 `licenses/` 增加 Unicode License 文本并在 NOTICES 标明 Unihan 来源。

## 5. 工具与数据来源证据

- 组件锁定与 SHA-256：`ime-m0/upstream.lock.json`
- 上游许可证文件：`ime-m0/upstream/weasel/LICENSE.txt`、`ime-m0/upstream/weasel/librime/LICENSE`、`ime-m0/upstream/rime-ice/LICENSE`、`ime-m0/downloads/rime-essay/LICENSE`、`ime-m0/downloads/opencc-portable/LICENSE.txt`、`ime-m0/upstream/weasel/deps/boost_1_84_0/LICENSE_1_0.txt`
- rime-ice 数据来源：[`ime-m0/upstream/rime-ice/others/docs/Credits.md`](file:///E:/WorkBuddyData/2026-12-31-10-48-41/ime-m0/upstream/rime-ice/others/docs/Credits.md)
- 本包 payload 清单与构建信息：`ime-m1/dist/build-info.json`、`ime-m1/packaging/stage/`
