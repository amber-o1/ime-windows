ime-android 安卓端导出包
========================

【推荐】单 APK（内置语法模型，装完即用）
  com.ime.windows.trime-v3.3.13-arm64-release.apk
  - 365,446,890 B (365.4 MB)
  - sha256 238c66fb6cc190acf0344cf0947d02659f69718a8649cc9d757a0b4c41f08335
  - 包名 com.ime.windows.trime（可与官方 Trime 并存），Android 8.0+，arm64
  - 内置：Trime 3.3.13 + rime-ice + M2/M3/M4 修复 + 万象语法模型 384MB
    （效果口径与 Windows 端一致：离线 156/163）
  - 安装：允许未知来源安装 → 系统键盘设置启用 → 选方案 rime_ice → 部署
    （首次启动会释放约 470MB 资产并编译，需要几分钟，请耐心等待）
  - 签名：自签 V3（证书 CN=ime-windows mobile）；
    升级更新必须使用同一 keystore（E:/android-build/trime/ime.keystore）

备选：官方 Trime + 配置 zip（轻量，不含语法模型）
  trime-v3.3.13-arm64-v8a.apk
    sha256 e7535ea421a25962eb2ea37c46ff867838e69d33ba6d935876ab84d108de5020
  ime-trime-config-m5.zip
    sha256 4b67c655be286e1e37ef6a783507cb9310ec393c8de95d472f6a76514372526d
  注意：Trime 3.3.x 用户目录为应用私有目录（Android/data/com.osfans.trime/files/rime），
  旧版才是 /sdcard/rime；配置需通过 Trime 的"配置导入"或文件管理器放入。
  效果口径 144/163（Trime 官方 APK 不含 octagram，语法模型不可用）。

验收要点（两方案通用）：
  znogguo→中国、mingtianjia→明天见、nh/nide 等缩写、中英混输句子、
  长句同音选词（单 APK 上应与 Windows 端 156/163 同水平）。

报告：ime-android/reports/{Android-eval.md, SingleAPK-plan.md, SingleAPK-build.md}
