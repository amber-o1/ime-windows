# 安卓单 APK 方案评估（v1）

日期：2027-01-01
问题：能否把「Trime 输入法 + 本项目 M5 配置」整理成**一个 APK** 直接安装？

## 结论

**可行，且是 Trime 官方支持的形态**：Trime 仓库自带 `app/src/main/assets/shared/`（内置 default.yaml、trime.yaml 键盘主题等，首次启动自动释放到 `/sdcard/rime`）。fork 后把该目录替换为我们的 M5 配置即可得到"装完即用"的单 APK——**不需要改任何 Java/Kotlin 代码**，只动 assets 与包名/品牌。

但**本机当前不具备构建条件**（无 Android SDK/NDK/Gradle，仅 Java 8），需先搭环境；瓶颈是下载量（约 5–10 GB）与网络速度。

## 单 APK 的产品定义

| 项 | 取值 |
|---|---|
| 包名 | `com.ime.windows.trime`（与官方并存，互不覆盖）或沿用 `com.osfans.trime`（覆盖安装）——需决策 |
| 应用名/图标 | 「ime-windows 移动版」/ 自定义图标（可选） |
| 内置配置 | M5 preset 全量（rime-ice + M2/M3/M4 修复；emoji 关、整句 3 候选、错拼别名、缩写、en_mixed），剔除 weasel/squirrel 专属文件 |
| 保留 | Trime 自带 `trime.yaml` 键盘主题（通用布局，配任意方案可用）；GPL-3.0 许可与来源声明 |
| 不内置 | 万象 `.gram`（Trime 无 octagram，放了也没用）；M2 神经模型（零收益） |
| 预期大小 | ~100–110 MB（Trime 9 MB + 配置资产 86 MB） |
| 效果口径 | 离线 144/163（无语法模型） |

## 里程碑拆分与工作量

| 阶段 | 内容 | 工作量 | 风险 |
|---|---|---|---|
| S1 环境搭建 | 安装 Android Studio（或 cmdline SDK+build-tools+platform-tools+NDK）+ JDK 17；`git clone --recursive` Trime（~1.5 GB，boost 子模块大，可 `--filter=blob:none`）；先原样构建一个 debug APK 验证链路 | 环境下载 **5–10 GB**，本机网络（75–300 KB/s）预计 3–8 小时或换网络/镜像；构建 1–2 h | Gradle/NDK 版本匹配；Windows 符号链接（开发者模式，失败自动改复制） |
| S2 配置替换 | 用 M5 配置覆盖 `assets/shared/`；处理与我们文件冲突的 Trime 自带项（punctuation/symbols 保留 Trime 版更稳，default.yaml 用我们的并合并 schema_list） | 0.5 天 | 首启释放逻辑在 3.3.x 的具体行为需真机验证（**待验证**：是"仅目录不存在时复制"还是每次覆盖） |
| S3 签名与验收 | 自签 keystore → assembleRelease；真机安装：选方案、部署、抽样验证 M4 的 10 个代表性用例（znogguo/mingtianjia/nh/zg/sh/yx/docker 句/sql 等） | 0.5 天 | 无 |
| S4 可选品牌化 | 应用名/图标/关于页/默认主题微调 | 0.5 天 | — |

合计：**环境顺利时 2–3 个工作日**；纯增量风险集中在 S1 下载与 S2 首启行为验证。

## 与现状（已交付两件套）的关系

- 已交付的「官方 APK + 配置 zip」（`ime-android/export/`）= 无需构建的等价方案，用户手工解压即可；单 APK 的增益只是"免去解压/复制一步 + 品牌化"。
- 两者可共存：单 APK 用独立包名，不与官方 Trime 冲突。

## 合规

- Trime 为 GPL-3.0：fork 后必须保持 GPL、保留版权与来源声明（内置 NOTICE 页/README 即可）；修改仅限 assets 与品牌资源，义务轻。
- 我们配置包随 rime-ice GPL-3.0 分发；不含万象 `.gram`，无新增许可义务。

## 需要用户决策的点

1. 是否投入（约 2–3 天，主要瓶颈是本机下载 5–10 GB 的环境）。
2. 包名与品牌：独立包名并存（推荐）还是覆盖官方 Trime。
3. 是否同时做品牌化（名称/图标）。

## 待验证清单（S1/S2 中确认）

- [ ] Trime 3.3.x 首启释放 assets/shared 的确切行为（仅首次 or 每次覆盖）
- [ ] 我们 default.yaml 的 schema_list 在 Trime 的方案切换 UI 中显示是否正常
- [ ] 32KB 页大小/targetSdk 等上架要求（仅对外分发 Google Play 时相关）
