# M1 报告：可安装的 Rime 发行版（ime-windows 0.18.0.0-m1）

- 日期：2026-12-31
- 范围：A 轨（Rime / Weasel，GPL-3.0）M1：可安装发行版（NSIS 安装包 + rime-ice 预设 + 卸载）、安装/卸载端到端验证、Win32 密码框回归、许可证与数据来源清单、本地改动推送到 fork。
- 结论：**M1 目标达成（通过）**。安装包在本机完成"静默安装 → 校验 → 静默卸载 → 校验 → 重新安装"全流程 27/27 项检查通过；安装后的发行版在全新用户配置下可正常输入中文；`ES_PASSWORD` 原生密码框与 Chromium 密码框均零组合、零候选、零学习；本地改动与 M1 交付物已在本地仓库提交到分支 `m1-baseline`（commit `bd9aa14`：Weasel 埋点；commit `ece38ff`：`ime-m1/` 脚本/报告/证据，共 31 个文件）。Fork 仓库已改名 `amber-o1/ime-windows`；**远端推送仍被 GitHub 写权限阻断**（连接器只读，返回 403 `Resource not accessible by integration`，见第 7 节与 `E://IME//push_fork.cmd`）。

## 1. 交付物

| 产物 | 路径 | 说明 |
|---|---|---|
| 安装包 | `ime-m1/dist/ime-windows-0.18.0.0-m1-setup.exe` | 23,531,277 bytes；sha256 `d0cb8d633b339008d911d2d517d32807895b4b53c56d64d3cd3637807a65fb52`；NSIS 3.10 构建，内置 LZMA 压缩 |
| 校验与构建信息 | `ime-m1/dist/SHA256SUMS.txt`、`ime-m1/dist/build-info.json`、`ime-m1/dist/makensis.log` | 可复现构建记录 |
| 打包脚本 | `ime-m1/packaging/build_installer.py`、`ime-m1/packaging/install-m1.nsi`、`ime-m1/packaging/assets/` | `python build_installer.py` 一键重新生成安装包 |
| 安装测试脚本 | `ime-m1/scripts/run_install_test_admin.cmd`、`ime-m1/scripts/install_test.ps1` | 一次提权完成安装→卸载→重装验证，输出 JSON/日志 |
| 密码框回归脚本 | `ime-m1/scripts/pw_edit_probe.ps1`、`ime-m1/scripts/watch_probe.py` | 原生 `ES_PASSWORD` EDIT 探针 + userdb 监视 |
| 测试证据 | `ime-m1/logs/install-test.json`、`install-test.log`、`final-pw-probe.json`、`verify-after-reinstall.json`、`trace-pw-final/` | 原始机器可读结果与 TSF 埋点 |
| 报告 | `ime-m1/reports/M1-report.md`、`M1-license-audit.md`、`M1-password-regression.md` | 本报告、合规清单、密码框回归 |

## 2. 发行版内容

安装包 payload 共 243 个文件 / 84,540,199 bytes（安装后 84.5MB），编译期由 `build_installer.py` 从锁定上游暂存到 `packaging/stage/`：

| 分类 | 文件数 | 内容 |
|---|---|---|
| 主程序与运行库（根目录） | 18 | `WeaselServer.exe` `WeaselDeployer.exe` `WeaselSetup.exe` `rime.dll`（librime 1.19.1 预编译，含 lua/octagram/predict）`WinSparkle.dll` `weasel.dll`（32 位 TSF）`weaselx64.dll`（64 位 TSF）`7z.exe/dll` `curl.exe/ca` `start_service.bat` `stop_service.bat` `WeaselLanguageProfile.ps1` `check_windows_version.js` + `LICENSE.txt` `README.txt` `THIRD-PARTY-NOTICES.md` |
| Win32 备用程序 | 4 | `Win32\WeaselServer.exe` `WeaselDeployer.exe` `rime.dll` `WinSparkle.dll`（32 位系统用） |
| 共享数据 | 47 | `data\weasel.yaml`、`data\essay.txt`、`data\opencc\*`（45 个 .ocd2/.json） |
| rime-ice 预设 | 166 | `preset\rime-ice\*`（iDvel/rime-ice@1b6b7d8f，51.5MB，去除 `.github`/`build`/`AGENTS.md`） |
| 第三方许可证 | 8 | `licenses\`：7-Zip、Boost、OpenCC、WinSparkle、curl、librime、rime-essay、rime-ice |

## 3. 安装包行为

- 默认安装目录 `C:\Program Files\Rime`（可选）；支持静默：`setup.exe /S [/D=目录]`；要求 Windows 8.1+ 与管理员权限。
- 安装流程：停止旧 `WeaselServer` → 复制程序/数据/预设/许可证 → `WeaselSetup.exe /s` 注册 TSF（复制 `weasel.dll` 到 SysWOW64、`weaselx64.dll` 到 System32）→ 写 `HKLM\Software\Rime\Weasel`（`WeaselRoot`/`InstallDir`）、卸载项、开始菜单"小狼毫"4 个快捷方式 → 写 64 位视图 `HKLM\...\Run`（`WeaselServer`）→ 若 `%APPDATA%\Rime` 尚无 `rime_ice.schema.yaml` 则复制 rime-ice 预设（xcopy）否则保留用户配置 → `WeaselDeployer.exe /deploy` 首次部署 → 写 `install-log.txt`（各步骤退出码与 Run 值回读）→ 启动 `WeaselServer.exe`。
- 卸载流程（`uninstall.exe`，支持 `/S`）：`WeaselServer /quit` → `WeaselSetup /u` 注销 TSF 并删除系统 DLL → 删除 `HKLM\Software\Rime`、卸载项、Run 值、开始菜单目录与安装目录；**保留 `%APPDATA%\Rime` 用户词库与配置**。

## 4. 安装/卸载端到端测试

- 方法：`run_install_test_admin.cmd`（右键以管理员身份运行）→ `install_test.ps1`，在 `E:\IME\WeaselM1` 依次执行：静默安装 → 采集状态 → 静默卸载（等待目录/进程/系统 DLL 全部消失）→ 采集状态 → 再次静默安装（保留为最终状态）。
- 证据：`logs/install-test.json`、`logs/install-test.log`、`logs/install-test-exit.log`。

**最终一轮（17:08–17:09，使用重构后的安装包与修正后的测试脚本）：27/27 项检查全部通过。**

| 阶段 | 关键结果 |
|---|---|
| 静默安装 | 退出码 0，耗时 13.3s；243 个文件齐全；`WeaselRoot=InstallDir=E:\IME\WeaselM1`；卸载项写入（DisplayName 小狼毫输入法 / DisplayVersion 0.18.0.0-m1 / UninstallString）；开始菜单 4 个 `.lnk`；System32/SysWOW64 `weasel.dll` 与安装源哈希一致；TSF 配置文件列表出现小狼毫；服务从 `E:\IME\WeaselM1\WeaselServer.exe` 运行 |
| 首次部署 | `%APPDATA%\Rime` 含 `rime_ice.schema.yaml`；`build\` 30 个文件/74MB，含 `rime_ice.prism.bin`、`rime_ice.table.bin`、`rime_ice.reverse.bin`；`weasel_setup_exit=0`、`deploy_exit=0` |
| 静默卸载 | 退出码 0，5s 内收敛；安装目录删除；System32/SysWOW64 `weasel.dll` 删除；`HKLM\Software\Rime`、卸载项、Run 值、开始菜单目录全部清除；`WeaselServer` 进程退出；`%APPDATA%\Rime` 保留 |
| 重新安装 | 退出码 0，耗时 15.5s；文件、注册表、TSF、快捷方式、服务状态恢复一致 |

**两处首轮失败（22/24）的定位与处理**（如实记录，均为测试侧/环境问题，非安装包缺陷）：
1. `deploy_build_generated`：测试脚本把 `(Get-ChildItem ... | Measure-Object).Count` 误写成 `@(...).Count`，恒得 1；实际首轮安装已生成 30 个构建文件。已修正表达式并新增 `rime_ice.*.bin` 存在性检查。
2. `run_value_written`：**本机安全管控会移除新增的开机启动项**。证据：① 用同一 NSIS 工具向 `HKCU\...\Run` 写入测试值，刚写完可读到、随后被清掉；② 本轮安装自带的 `install-log.txt` 在写完 `HKLM\...\Run\WeaselServer` 后立刻回读得到 `"E:\IME\WeaselM1\WeaselServer.exe"`，但数秒后外部实时查询该值已为空；③ M0 阶段也曾出现 Run 键写入被回滚。已将"安装程序回读值"纳入检查项（`installer_logged_run_value`）。**在无端点管控的普通机器上该自启动项应可持久化，但本机无法验证持久性**（见第 7 节）。
3. 全新用户配置的"复制预设"分支：首次静默安装（16:34，`%APPDATA%\Rime` 不存在）执行了 `xcopy` 复制与 `/deploy`，之后 `build\` 出现 30 个构建文件、`rime_ice.schema.yaml` 就位；后续两轮安装因配置已存在走 `kept_existing` 分支（保留用户配置）。

## 5. 安装后功能复测

- 最终重装（17:09）后运行 `pw_edit_probe.ps1`（`logs/verify-after-reinstall.json`，PID 39492）：普通 EDIT 输入 `zhongguo ` → **`中国`**，候选窗可见；密码 EDIT 输入 `zhongguo ` → 字面量 `zhongguo `、候选窗全程不可见（9/9 采样为 0）。
- 全新配置首次部署后（17:02，`logs/final-pw-probe.json`）：同样 `中国` / 字面量 `zhongguo `，TSF 埋点 PW 阶段 0 条事件；userdb 仅在普通框提交后出现一次 +68 字节学习写入（50ms 监视器 `logs/watch-probe.json` 显示写入发生在提交后 180ms，密码窗口内无变化）。
- 结论：发行版安装即用（rime-ice 为默认方案），且不改动 M0 的安全结论。

## 6. 密码框回归与许可证

- 密码框：`reports/M1-password-regression.md` —— Win32 `ES_PASSWORD` EDIT（`es_password=1, password_char=0x2A`）**通过**：TSF 零事件、零 IPC、无候选、字面输入、userdb 数据文件零写入；同进程普通 EDIT 对照正常输出"中国"。与 M0 的 Chromium 密码域结论（宿主设置 `GUID_COMPARTMENT_KEYBOARD_DISABLED`）一致；**无需修改 Weasel 代码**。另记录一个既有 UI 现象：新 server 会话首键会弹约 1.2s 自动隐藏的 schema 提示（同为 `WeaselPanel`），探针已等待其消失再测，避免假阳性。
- 许可证：`reports/M1-license-audit.md` —— 8 个主要组件许可证全文随安装包安装到 `licenses\`；`THIRD-PARTY-NOTICES.md` 列明组件与 rime-ice 数据来源。**公开对外分发前**仍需关闭：腾讯词向量（上游标注 CC BY 3.0）再分发授权复核、华宇野风词库/现代常用词表来源留证、rime-ice 汇编 GPL-3.0-only 兼容确认、源码对外可得（D1–D6）。

## 7. 未闭环 / 风险与后续

1. **Run 键持久化**：受本机端点管控影响未能验证"重启后自启"；在普通机器需人工确认（安装后 `reg query HKLM\Software\Microsoft\Windows\CurrentVersion\Run /v WeaselServer` 应存在）。当前机器上安装完成后需要手动启动 `E:\IME\WeaselM1\WeaselServer.exe`（本轮安装程序已启动的服务仍在运行）。
2. **安装包签名**：安装包与二进制均未做代码签名，SmartScreen/企业管控可能拦截；对外发布需签名（EV/OV 证书）。
3. **升级安装**：本次测试已验证"覆盖重装"与"卸载后重装"，未做旧版本（官方 0.18.0 安装包）→ M1 的原地升级路径。
4. **分发渠道**：安装包目前仅本地 `ime-m1/dist/`；未上传 GitHub Releases（文件 23.5MB，API 不适用）。
5. **M0 遗留项**（不阻塞 M1）：Word/WPS、VS Code（未安装）、Windows Terminal 宿主端到端、UWP 设置搜索、RDP、多屏混合 DPI、多窗口并发 `g_api_mutex` 排队、4M 同步 Filter 延迟（依赖 M2）。
6. **Fork 推送**：本地仓库 `ime-m0/upstream/weasel` 已在分支 `m1-baseline` 上提交两个 commit（`bd9aa14` Weasel 埋点 + `ece38ff` 加入 `ime-m1/`，相对上游 `master` 共 31 文件 / +2619 行）。**仓库已改名成功**：`https://github.com/amber-o1/ime-windows`（API 200，fork=true，default=master；旧地址 `amber-o1/weasel` 返回 301 重定向）。**但远端推送仍未成功**：WorkBuddy GitHub 连接器（amber-o1）只读，向改名后的仓库创建分支引用仍返回 `403 Resource not accessible by integration`；本机 git 直连 `github.com:443` 超时、系统代理 502、无 git 凭据。一键推送脚本已更新为 `E://IME//push_fork.cmd`（推 `https://github.com/amber-o1/ime-windows.git m1-baseline`，在可访问 GitHub 的网络下按提示登录一次即可）。注：已发布安装包内嵌的 `THIRD-PARTY-NOTICES.md` 仍写旧地址 `amber-o1/weasel`（301 重定向有效）；仓库中的源文件已更新为新地址，下次重打包生效。为保持已测试安装包哈希（`d0cb8d63…fb52`）不变，本轮未重打包。

## 8. 复现步骤

```powershell
# 1) 重建安装包（免管理员）
python E:\WorkBuddyData\2026-12-31-10-48-41\ime-m1\packaging\build_installer.py

# 2) 安装/卸载端到端测试（右键以管理员身份运行，或从管理员终端）
E:\IME\run_m1_install_test.cmd
# 结果: ime-m1\logs\install-test.json / install-test.log

# 3) 密码框回归（免管理员；TraceEnabled 可临时置 1 获取 TSF 埋点）
powershell -NoProfile -STA -ExecutionPolicy Bypass -File ime-m1\scripts\pw_edit_probe.ps1 -OutFile ime-m1\logs\pw.json

# 4) 重建后校验安装包哈希
certutil -hashfile ime-m1\dist\ime-windows-0.18.0.0-m1-setup.exe SHA256
```
