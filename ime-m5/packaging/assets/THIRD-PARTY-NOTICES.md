# 第三方组件与许可证声明（ime-windows M5）

本发行版（`ime-windows 0.18.0.0-m5`）由下列开源组件构成或包含其数据。
`licenses/` 目录随安装包分发主要许可证全文。

## 1. 可执行程序与运行库

| 组件 | 版本 / 锁定 | 许可证 | 来源 | 说明 |
|---|---|---|---|---|
| Weasel（小狼毫前端） | `rime/weasel@2fa60f0a` + 本地 ETW 埋点补丁（默认关闭） | **GPL-3.0**（`LICENSE.txt`） | https://github.com/rime/weasel | `WeaselServer.exe` `WeaselDeployer.exe` `WeaselSetup.exe` `weasel.dll` `weaselx64.dll` `WinSparkle.dll`（动态链接）等 |
| librime | 1.19.1（官方 Windows msvc 预编译 x64/x86） | **BSD-3-Clause**（`licenses/librime-BSD-3-Clause.txt`） | https://github.com/rime/librime/releases/tag/1.19.1 | `rime.dll`；内含插件见下表 |
| librime-lua | `bebfd62`（librime 1.19.1 预编译内置） | BSD-3-Clause | https://github.com/hchunhui/librime-lua | Lua 插件 |
| librime-octagram | `57d18b9`（内置） | BSD-3-Clause | https://github.com/lotem/librime-octagram | 八股文语法模型插件 |
| librime-predict | `920bd41`（内置） | BSD-3-Clause | https://github.com/rime/librime-predict | 联想插件 |
| OpenCC 数据 | 1.4.2 数据文件（`data/opencc/*.ocd2,*.json`） | **Apache-2.0**（`licenses/OpenCC-Apache-2.0.txt`） | https://github.com/BYVoid/OpenCC | 仅数据文件，`libopencc` 静态编入 librime |
| Boost | 1.84.0（静态链接进 Weasel 可执行文件） | **BSL-1.0**（`licenses/Boost-BSL-1.0.txt`） | https://www.boost.org/ | filesystem/json/locale/regex/serialization/system/thread |
| WinSparkle | 随 Weasel 附带的 `WinSparkle.dll` | **MIT**（`licenses/WinSparkle-MIT.txt`） | https://github.com/vslavik/winsparkle | 自动更新库（本发行版未启用更新检查） |
| 7-Zip | `7z.exe` / `7z.dll` | **LGPL-2.1+ with unRAR restriction**（`licenses/7-Zip-LGPL.txt`） | https://www.7-zip.org/ | 解压辅助工具 |
| curl | `curl.exe` + CA bundle | **curl license**（`licenses/curl.txt`） | https://curl.se/ | 下载辅助工具 |
| rime-essay | master 快照（`essay.txt`，M0 引导数据） | **LGPL-3.0**（`licenses/rime-essay-LGPL-3.0.txt`） | https://github.com/rime/rime-essay | 共享字频/词频数据 |

librime 内部静态使用的第三方库（不单独分发二进制）：glog（BSD-3-Clause）、googletest（BSD-3-Clause，仅测试）、LevelDB（BSD-3-Clause）、marisa-trie（BSD-2-Clause / LGPL-2.1 双许可）、yaml-cpp（MIT）、OpenCC（Apache-2.0）、Lua（MIT）、Boost（BSL-1.0）。

## 2. 输入方案与词典数据

| 组件 | 版本 / 锁定 | 许可证 | 来源 |
|---|---|---|---|
| rime-ice（雾凇拼音） | `iDvel/rime-ice@1b6b7d8f`（`preset/rime-ice`，首次安装复制到 `%APPDATA%\Rime`） | **GPL-3.0-only**（`licenses/rime-ice-GPL-3.0.txt`） | https://github.com/iDvel/rime-ice |
| M2 规则修复配置 | `rime_ice.custom.yaml`（`switches/@3/reset: 0`、`translator/max_sentences: 3`）与 `custom_phrase.txt` 追加的 5 条精确编码别名 | 本项目自写配置数据，随 rime-ice 以 GPL-3.0 分发 | 本仓库 `ime-m2/fix/` |
| M3 规则/生成修复配置 | `custom_phrase` 别名表（4 缩写 + 自动生成的 1-编辑错拼别名 58,861 条，源数据派生自 rime-ice 词库与权重）、`en_mixed.dict.yaml`（20 个小写英文技术词）、`rime_ice.dict.yaml` 导入项 | 本项目自写/派生配置，随 rime-ice 以 GPL-3.0 分发 | 本仓库 `ime-m3/fix/`（生成器 `ime-m3/scripts/build_typo_aliases.py`） |
| M4 快速修正配置 | `custom_phrase.txt` 追加的 2 条精确编码别名（`明天见/mingtianjia`、`中国/znogguo`） | 本项目自写配置，随 rime-ice 以 GPL-3.0 分发 | 本仓库 `ime-m4/fix/custom_phrase_m4_add.txt` |
| wanxiang 语法模型（可选组件，独立安装包） | `wanxiang-lts-zh-hans.gram`（384 MB，来源 amzxyz/RIME-LMDG release `LTS`） | **CC-BY-4.0**（署名；作者声明语料为约 32–48 GB 混合网络语料，第三方语料权属未在上游完整披露，再分发前需法务复核） | https://github.com/amzxyz/rime-wanxiang-data |

### rime-ice 数据来源（引自上游 `others/docs/Credits.md`）

| 数据 | 来源 | 上游标注的许可/说明 |
|---|---|---|
| 通用规范汉字表（8105 字） | 教育部 / iDvel 整理 | 政府公开标准文件 |
| Unihan 字库（4 万字） | Unicode Consortium | Unicode License v3 |
| 现代汉语常用词表 | 国家语言文字工作委员会 | 公开标准词表 |
| 华宇野风词库 | 野风（thunisoft 论坛） | 上游标注 Public Domain |
| 简化字八股文 | `rime/rime-essay-simp` | LGPL-3.0 |
| 清华大学开源词库 THUOCL | THUNLP | MIT |
| 腾讯词向量整理词表 | Tencent AI Lab，@Huandeep 整理 | 上游标注 CC BY 3.0 |
| melt_eng（英文词表/方案） | @tumuyan | Apache-2.0 |
| 部件拆字方案 | @mirtlecn | GPL-3.0 |
| 长词优先插件 melt.lua | @tumuyan | Apache-2.0 |
| Unicode 插件 | @shewer | MIT |
| 数字/人民币大写插件 | @98wubi | LGPL-3.0 |

**合规提示**：rime-ice 整体按 GPL-3.0-only 发布，但其词库为多来源汇编，其中“腾讯词向量整理词表”（上游标注 CC BY 3.0）、“华宇野风词库”（上游标注 Public Domain）等来源的原始授权条款需由分发方在对外公开发行前逐项复核署名与再分发条件。本 M5 构建仅用于内部测试与授权评估，公开分发前应完成法务复核（详见 `reports/M1-license-audit.md`）。

## 3. 本发行版义务摘要

- Weasel、rime-ice 均为 GPL-3.0：对外分发二进制时须同时提供对应源码（含本仓库的本地补丁）与 GPL-3.0 全文，并保留版权声明。
- rime-essay 为 LGPL-3.0：以数据文件形式随包分发，须附许可证全文与源码获取方式。
- OpenCC 数据为 Apache-2.0：须保留 NOTICE/许可证与变更说明（本包未修改数据文件）。
- 其余组件（BSD/MIT/BSL/Apache/curl/7-Zip）须在文档中保留版权与许可声明。

源码获取：本项目 fork `https://github.com/amber-o1/ime-windows`（原 `amber-o1/weasel`，旧地址自动重定向），分支 `m4`/`m5`（含 `m3`、`m2-offline`、`m1-baseline`）；上游见上表链接。
