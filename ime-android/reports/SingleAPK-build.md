# 安卓单 APK 构建与交付记录（S1–S3 已执行）

日期：2026-12-31 晚 ~ 2027-01-02 凌晨
用户决策：独立包名并存（`com.ime.windows.trime`），暂不做品牌化（名称/图标默认）。

## 交付物

**`ime-android/export/com.ime.windows.trime-v3.3.13-arm64-release.apk`**

| 项 | 值 |
|---|---|
| 大小 | 365,446,890 B（365.4 MB） |
| SHA256 | `238c66fb6cc190acf0344cf0947d02659f69718a8649cc9d757a0b4c41f08335` |
| 包名 | `com.ime.windows.trime`（与官方 Trime 并存） |
| 签名 | 自签 V3.0 scheme，证书 `CN=ime-windows mobile`（cert sha256 `4eddd6bc…446cd`） |
| 内置 | Trime 3.3.13 运行时（含 **librime-octagram**）+ M5 配置（rime-ice + M2/M3/M4 修复）+ **万象语法模型 384 MB** + `checksums.json`（首启按差异自动释放到应用私有目录） |
| 预期效果 | **156/163 同口径**（语法模型可用——源码构建的 librime 含 octagram，推翻此前"安卓端不支持"的判断） |
| 基线 | 基于 Trime 官方 v3.3.13 tag 源码；仅改 `applicationId` 与 `assets/shared`（M5 配置 + .gram），无代码改动 |

## 构建环境（S1，`E:\android-build\`）

| 组件 | 版本/位置 |
|---|---|
| JDK | Microsoft OpenJDK 17.0.13（`E:\android-build\jdk\jdk-17.0.13+11`） |
| Android SDK | `E:\android-build\sdk`（platforms;android-37.0、build-tools;37.0.0、ndk;**30.0.16248370**、cmake;**4.1.2**——Trime 约定插件 `Versions.kt` 指定） |
| Gradle | 9.8.1（wrapper，已预置到 `~/.gradle/wrapper/dists/...`，腾讯镜像下载） |
| 源码 | `E:\android-build\trime`（tag v3.3.13，depth 1 + 子模块） |

## 关键坑与修复（复现必读）

1. **子模块固定提交**：`--shallow-submodules` 拉的是 HEAD 而非记录的提交；librime（1.19.2@56737cd）、librime-lua/-deps（6da5d6c）、octagram、predict、snappy 需逐个 `fetch <sha> --depth 1` 精确对齐（代理 502 多重试即可）。librime 自身子模块（glog/leveldb/yaml-cpp/googletest/marisa/opencc）用 `--filter=blob:none --no-checkout` + 按 SHA fetch + checkout，避免全量历史下载。
2. **Windows 无符号链接**：`assets/shared` 的 16 个符号链接变成文本文件，必须还原为真实文件（脚本 `ime-android/scripts/patch_trime_assets.py`）。
3. **构建期网络下载**：`cmake/Boost.cmake` 会自动下载 boost-1.92.0-cmake.tar.xz（107.9 MB，sha256 `9bed7612…d9088d`）——提前放到 `app/src/main/jni/boost-1.92.0.tar.xz` 即跳过；但 `file(ARCHIVE_EXTRACT)` 在本机静默失败，改用 Python lzma+tar 解包并把 `boost-1.92.0` 改名 `boost`。
4. **Lua 5.4 源码**：librime 内置的 librime-lua 插件要求 `plugins/librime-lua/thirdparty/lua5.4/`；从 hchunhui/librime-lua 的 **thirdparty 分支**（根目录直接是 lua5.4/，提交 9e5bb71）取 60 个文件放入。
5. **配置注入**：Trime 3.3.x 用 `checksums.json`（`data-checksums` 约定插件在构建时自动生成）做首启资产同步，配置只需放进 `assets/shared/`；用户目录为应用私有目录（不再是 /sdcard/rime）。
6. **签名**：约定插件没读到 `keystore.properties`（产出 unsigned APK）；直接用 build-tools 的 `zipalign -f -p 4` + `apksigner sign` 手动签名。keystore：`E:\android-build\trime\ime.keystore`（alias `ime`，store/key 密码 `ime-android-2027`——本机自签，后续升级更新必须用同一 keystore，请备份）。

## 验收状态

- [x] APK 构建成功（BUILD SUCCESSFUL in 21m，59 tasks）
- [x] 资产抽验：`assets/shared/{wanxiang-lts-zh-hans.gram, custom_phrase.txt, default.yaml, cn_dicts/base.dict.yaml, lua/*}` 均在包内；`checksums.json` 已生成
- [x] zipalign + apksigner V3 签名校验通过
- [ ] **真机验收（待用户）**：安装 → 键盘启用 → 选方案 rime_ice → 部署 → 打字验证（重点：`znogguo`→中国、`mingtianjia`→明天见、整句同音选词、中英混输、语法模型生效<部署日志无 octagram 报错>）
- 注意：首启资产同步约 470 MB，部署可能需要数分钟；模型加载进内存的量以真机观察为准（mmap）

## 复现命令

```powershell
# 环境（S1）见上表；以下为增量复现：
E:\android-build\ime-m2-venv\Scripts\python.exe ime-android\scripts\patch_trime_assets.py   # 注入配置（见 ime-android/scripts/）
cd E:\android-build\trime
set JAVA_HOME=E:\android-build\jdk\jdk-17.0.13+11
gradlew.bat assembleRelease --no-daemon
# 签名（见"关键坑"第 6 条）
```
