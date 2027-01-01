小狼毫输入法（ime-windows M2 发行版）
======================================

版本: 0.18.0.0-m2
上游: Weasel 2fa60f0a + librime 1.19.1 + rime-ice 1b6b7d8f
许可: GPL-3.0（详见 LICENSE.txt 与 THIRD-PARTY-NOTICES.md）

这是一个基于 Rime / Weasel 的 Windows 中文输入法发行版，预置 rime-ice（雾凇拼音）方案，
同时提供 64 位与 32 位 TSF 文本服务，覆盖 64 位与 32 位应用。
M2 版本附带规则/生成修复：emoji 候选默认关闭、整句候选数 3、5 条不完整拼音纠错别名
（zhonggu→中国、beijin→北京、niho→你好、nihap→你好、jintiantianqihenha→今天天气很好）。

安装
----
运行 ime-windows-0.18.0.0-m2-setup.exe，按提示完成安装（需要管理员权限）。
静默安装：ime-windows-0.18.0.0-m2-setup.exe /S [/D=安装目录]

安装程序会：
1. 复制程序与数据到安装目录（默认 C:\Program Files\Rime）；
2. 调用 WeaselSetup.exe /s 注册 TSF 文本服务；
3. 若当前用户目录 %APPDATA%\Rime 尚无 rime_ice 配置，则复制 rime-ice 预设（已内置 M2 修复）；
4. 对已有用户目录幂等应用 M2 修复：缺少 rime_ice.custom.yaml 时写入；custom_phrase.txt 缺少别名时追加（不覆盖用户已有自定义）；
5. 运行 WeaselDeployer.exe /deploy 完成部署；
6. 写入开始菜单快捷方式、卸载信息与开机启动项（WeaselServer）；
7. 启动算法服务 WeaselServer.exe。

使用
----
1. 按 Win+Space 选择“小狼毫”，或在 设置 → 时间和语言 → 语言和区域 → 中文(简体) → 选项 → 添加键盘 中确认已存在。
2. 默认方案为 rime_ice（雾凇拼音，全拼）。按 F4 可切换方案与开关（emoji 默认关闭，可在 F4 里打开）。
3. 开始菜单 → 小狼毫：重新部署、输入法设定、使用说明、卸载小狼毫。

安装目录说明
------------
WeaselServer.exe      算法服务（常驻进程）
WeaselDeployer.exe    部署 / 设置 / 词典管理
WeaselSetup.exe       TSF 注册工具
weaselx64.dll         64 位 TSF 文本服务（安装到 System32\weasel.dll）
weasel.dll            32 位 TSF 文本服务（安装到 SysWOW64\weasel.dll）
rime.dll              librime 1.19.1 运行库（含 lua / octagram / predict 插件）
data\                 共享数据（weasel.yaml、essay.txt、OpenCC 数据）
preset\rime-ice\      雾凇拼音预设（含 M2 修复，仅复制到用户目录，不直接被程序读取）
preset\m2-fix\        M2 修复补丁文件（用于已有用户目录的幂等升级）
licenses\             第三方许可证文本

卸载
----
开始菜单 → 小狼毫 → 卸载小狼毫，或运行安装目录下的 uninstall.exe，
或在 设置 → 应用 → 已安装的应用 中找到“小狼毫输入法”卸载。

注意
----
- 卸载不会删除 %APPDATA%\Rime 下的用户词典与自定义配置（含 M2 修复文件）。
- 安装程序会自动尝试停止正在运行的旧版小狼毫服务。
- 本发行版未启用自动更新检查。
- 本发行版是内部 M2 构建产物，不含任何在线服务或数据上传。
