# 安卓端方案评估与导出说明

日期：2027-01-01。问题：把项目带到安卓端，"安装包"怎么出、值多少工作量、有什么限制。

## 结论先行

**安卓端没有"把 Windows 输入法直接打个 APK"这回事**——安卓输入法是独立的应用程序，Rime 生态的现成开源前端是 **Trime（同文，GPL-3.0）** 和 **fcitx5-android**。因此项目在安卓端的正确形态是：**官方前端 APK + 我们的 Rime 配置包**（今天即可交付），而不是自研 APK（本机环境不具备，且工作量 1–2 天起）。

已导出（`ime-android/export/`）：

| 文件 | 大小 | sha256 | 说明 |
|---|---|---|---|
| `trime-v3.3.13-arm64-v8a.apk` | 9,252,039 B | `e7535ea4…de5020` | **Trime 官方 v3.3.13**（2026-11-01 发布，arm64-v8a，适用绝大多数现代安卓手机，需 Android 8.0+） |
| `ime-trime-config-m5.zip` | 16,121,666 B | `4b67c655…14372526d` | **我们的 Rime 配置包**：M5 preset 全量（rime-ice + M2/M3/M4 修复：emoji 关、max_sentences 3、缩写+58,861 错拼别名、en_mixed 小写英文词表），已剔除 Windows 前端专属文件（weasel.yaml/squirrel.yaml/recipe） |

## 安装步骤（真机）

1. 安装 `trime-v3.3.13-arm64-v8a.apk`（系统设置允许安装未知来源，或用 adb install）。
2. 把 `ime-trime-config-m5.zip` 解压到手机的 `/sdcard/rime/` 目录（Trime 的用户目录；旧版本为 `/sdcard/Trime/rime`，以 Trime「设置→关于/目录」显示为准）——解压出的 `rime` 文件夹内容覆盖到该目录下。
3. Trime 里选择方案 `rime_ice`（雾凇拼音）→「部署」。首次部署约 1–2 分钟。
4. 效果口径：**等同 Windows 端"无语法模型"状态 = 离线 144/163**（emoji 关、整句 3 候选、错拼纠错、缩写、中英混输全部生效）。

## 已知限制（重要）

1. **语法模型（156/163 的关键）在安卓端不可用**：Trime 内置的 librime **不含 octagram 插件**（其第三方清单中无此项），`.gram` 文件放进去只会报加载失败，不影响其他功能。这就是安卓端比 Windows 端少 12 分的原因。
2. M2 的神经模型（4M/31M ONNX）**明确不移植**：M2 已证明零收益，安卓端引入只会增加体积与功耗。
3. Trime 键盘 UI 与 Windows 不同（自带主题/键盘布局），候选窗交互、悬浮窗行为是 Trime 自己的实现——不属本项目范围。
4. fcitx5-android 路线的 rime 插件是否含 octagram **未验证**（待验证项），若验证通过则 156/163 在安卓可期。

## 方案对比

| 方案 | 内容 | 成本 | 结论 |
|---|---|---|---|
| **A. 官方 Trime + 配置包（已交付）** | 官方 APK + 我们的配置 zip | 0（已完成） | **推荐起步**；用户 5 分钟上手 |
| B. 定制 APK | fork Trime（GPL-3.0 传染），内置配置/品牌/签名 | 本机需装 Android Studio（SDK+NDK+JDK17 约 10 GB）+ 1.5 GB 源码 + Gradle 依赖下载；本机网络慢，预计 **1–2 天**，且收益主要是"开箱即用" | 缓做；如需对外分发再考虑 |
| C. fcitx5-android + rime 插件 | 若其 rime 插件含 octagram 则语法模型可用 | 验证 0.5 天；其余同 B | **待验证**（先在真机装 fcitx5-android + plugin.rime 放 `.gram` 试部署） |
| D. 语法模型进安卓 | 需自带 octagram 的 librime（自行编译 android-rime + octagram，NDK 交叉编译） | 2–3 天起 | 依赖 B/C，收益 +12/163，性价比中等 |

## 合规

- Trime：GPL-3.0（自 fork 需开源）；APK 本体来自官方 release，未修改，无需额外义务。
- 我们的配置包：随 rime-ice 以 GPL-3.0 分发（与 Windows 端一致）。
- 万象 `.gram`（CC-BY-4.0）**未包含**在安卓导出物中（Trime 不支持），不产生额外义务。

## 复现命令（构建导出物）

```bash
# APK（官方 release 资产）
curl -L -o ime-android/export/trime-v3.3.13-arm64-v8a.apk \
  https://github.com/osfans/trime/releases/download/v3.3.13/com.osfans.trime-v3.3.13-0-gb5cad1a4-arm64-v8a-release.apk
# 配置包（M5 preset 剔除 weasel/squirrel/recipe 后 zip）
# 见 ime-android/export/ 下成品；源 = ime-m5/packaging/stage/preset/rime-ice
```
