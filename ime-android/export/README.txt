ime-android 安卓端导出包
========================

内容（2027-01-01）：
  trime-v3.3.13-arm64-v8a.apk      Trime（同文输入法）官方 v3.3.13，arm64-v8a，Android 8.0+
                                   sha256 e7535ea421a25962eb2ea37c46ff867838e69d33ba6d935876ab84d108de5020
  ime-trime-config-m5.zip          本项目的 Rime 配置包（M5：rime-ice + M2/M3/M4 修复，
                                   已剔除 weasel/squirrel/recipe 等 Windows 专属文件）
                                   sha256 4b67c655be286e1e37ef6a783507cb9310ec393c8de95d472f6a76514372526d

安装步骤：
  1. 安装 APK（允许未知来源，或 adb install）。
  2. 解压 ime-trime-config-m5.zip，把其中的 rime\ 目录内容覆盖到手机
     /sdcard/rime/（Trime 用户目录，以 Trime 设置里显示的为准）。
  3. Trime 内选择方案 rime_ice → 部署。
  4. 效果 = Windows 端"无语法模型"口径（离线 144/163）：
     emoji 关、整句 3 候选、错拼纠错、缩写、中英混输全部生效。
  5. 已知限制：Trime 的 librime 不含 octagram，语法模型（Windows 端 156/163
     的关键）在安卓端暂不可用；详见 ime-android/reports/Android-eval.md。
