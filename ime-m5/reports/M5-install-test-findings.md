# M5 安装器端到端测试：结论与修复步骤记录

日期：2027-01-01
对象：`ime-windows-0.18.0.0-m5-setup.exe`（基础包）+ `ime-windows-0.18.0.0-m5-grammar-wanxiang-setup.exe`（万象语法模型可选组件）
脚本：`ime-m5/scripts/install_test_m5.ps1`（管理员运行，共四轮迭代后 **35/35 全过、exit 0**，实机探针 4×28/28）

---

## 1. 测试设计（最终形态）

| 阶段 | 内容 | 验证点 |
|---|---|---|
| 0-pre 清场 | 若已存在基础包（任意目录）则按注册表 UninstallString 静默卸载并轮询清理完成 | 保证测试从干净状态开始 |
| 0 模拟旧用户 | 备份实机用户数据到 `logs/m5-install-test-backup/`；写入 M3 版 yaml/词表、移除 `.gram` | 从"M3 旧用户"场景出发 |
| A 基础包静默安装 | `/S /D=E:\IME\WeaselM1` | install-log 各项、m4 别名追加、编译产物**无** grammar 块、卸载项版本、探针 28/28 |
| B 语法组件静默安装 | user 级安装 | `.gram` sha256、配置备份+合并、`deploy_exit=0`、编译产物含 grammar 块、探针 28/28 |
| C 基础包卸载→重装 | 卸载→轮询清理→重装 | 用户数据与语法模型保留、幂等 `present`、语法配置未被触碰、探针 28/28 |
| D 语法组件卸载→重装 | 卸载→轮询→重装 | 恢复 `.pre-grammar`、删除 `.gram`、探针 28/28 |

结果 JSON：`ime-m5/logs/install-test-m5.json`；日志 `install-test-m5.log`、退出码 `install-test-m5-exit.log`。

---

## 2. 四轮迭代的结论与修复步骤

### 第一轮：26/35 —— 功能全对，检查方式有 3 类误报 + 卸载竞态

| # | 现象 | 根因 | 修复 |
|---|---|---|---|
| 1 | `base_phrase_m4_lines` FAIL（安装器日志 `m4_custom_phrase=appended` 正常） | 测试脚本含**中文字面量**（`"中国\tznogguo"`）但文件是**无 BOM 的 UTF-8**；`powershell -File` 按 ANSI（GBK）读取 → 中文变乱码 → 整行匹配计数 0。数据本身正确（996,549 B、两条别名各 1 次、无 BOM，事后逐字节复核） | 脚本改写为 **UTF-8 带 BOM**；检查增加 `counts=x/y size=` 明细 |
| 2 | `base_uninst_key_version` / `base_uninstall_clean` FAIL（reg 为空） | NSIS 写注册表在 **32 位视图**；PowerShell 默认读 64 位视图 | 读写均改用 `[Microsoft.Win32.RegistryKey]::OpenBaseKey('LocalMachine','Registry32')` |
| 3 | C 阶段重装后目录"消失"、探针报 `Weasel TSF profile not active`（passed=0） | **NSIS 卸载器自复制后立即返回**（exit 0 仅代表启动成功），清理仍在后台进行；重装和探针撞上未完成的清理（TSF 注册被后到的 `WeaselSetup /u` 注销、$INSTDIR 文件被后删） | 卸载后**轮询等待清理真正完成**再继续（见第二轮） |
| 4 | 数据复核结论 | `custom_phrase.txt` 字节、别名、BOM 全部正确；`install-log` m2/m3/m4 全部符合预期 → **安装器本身无缺陷**，全部是测试脚本的时序/编码/视图问题 | — |

### 第二轮：脚本中断 —— Stop-Weasel 的路径依赖 + 等待条件不足

| # | 现象 | 根因 | 修复 |
|---|---|---|---|
| 1 | C 阶段探针前脚本崩溃：`无法将 E:\IME\WeaselM1\WeaselServer.exe 识别为 cmdlet` | `Stop-Weasel` 用 `& "$InstDir\WeaselServer.exe" /q`；基础包卸载后该文件不存在，`ErrorActionPreference=Stop` 直接终止脚本 | `Stop-Weasel` 改为 `Get-Process WeaselServer \| Stop-Process -Force`（不依赖文件路径） |
| 2 | 重装后 install-log 缺失、$INSTDIR 被清空 | 卸载清理比第一轮的等待条件慢：等待条件只覆盖 server/dll/注册表，但 **preset 大目录（~86 MB）删除更慢**，重装写完的文件随后被后台清理删掉 | 等待条件升级为**整个 $INSTDIR 删除完毕**（`uninstall.exe`、`preset`、注册表键三者皆无） |

### 第三轮：装错目录 —— InstallDirRegKey 缺失时 NSIS 落默认目录

| # | 现象 | 根因 | 修复 |
|---|---|---|---|
| 1 | `base_version_m5` 等 4 项 FAIL；语法组件日志出现 `deployer_dir=C:\Program Files\Rime` | 第二轮中断后注册表 `HKLM\Software\Rime\Weasel\InstallDir` 被卸载清掉；NSIS `InstallDirRegKey` 回退到脚本默认 `C:\Program Files\Rime`，后续所有以 $InstDir 为准的检查错位 | 基础包静默安装**显式传 `/D=E:\IME\WeaselM1`**（NSIS /D 必须为最后一个参数、不带引号）；第 0 阶段增加"pre-clean"：按注册表 UninstallString 卸载任何已存在的安装并轮询到 $INSTDIR 删除完成 |

### 第四轮：35/35 全过（18:13–18:20，6m51s）

- 基础包 10.1 s 安装：`m4_custom_phrase=appended`、m2/m3 幂等 present、deploy 0、编译产物无 grammar、探针 28/28。
- 语法组件 26.1 s 安装：`.gram` sha256 一致（`f524299e…a742b`）、配置备份+合并、deploy 0、build 含 `grammar:` 块与 `max_homophones: 8`、探针 28/28。
- 基础包卸载（清理轮询 7 次通过）→ 用户数据/语法模型保留 → 重装幂等 → 探针 28/28。
- 语法卸载（恢复配置、删模型）→ 探针 28/28 → 重装 → 探针 28/28。

---

## 3. 固化下来的工程结论（后续里程碑直接复用）

1. **NSIS 卸载器是异步的**：`uninstall.exe /S` 返回仅表示"自复制完成"。任何卸载后的检查/下一步操作前，必须轮询等待删除完成——基础包要等**整个安装目录**（含 preset ~86 MB，实测约 5–8 s）+ 注册表键消失；语法组件等 `.gram` 消失。
2. **Rime/Weasel 的 HKLM 键在 32 位视图**：NSIS 默认写 32 位；PowerShell/脚本读写需 `Registry32`，否则读到"键不存在"的假象。
3. **静默安装要显式 `/D=<dir>`**：`InstallDirRegKey` 被卸载清掉后（卸载会删 `HKLM\Software\Rime`），NSIS 会落到脚本的默认目录（Program Files），导致后续路径全部错位。
4. **含中文的 .ps1 必须 UTF-8 带 BOM**：`powershell -File` 对无 BOM 文件按 ANSI 解析，中文字面量静默变乱码（匹配/比较全错，且不报错）。
5. **探针前先停 WeaselServer**：安装/卸载/部署与探针并发时存在竞态（TSF 注册可能被后到的清理注销）；统一 `Stop-Process` 后让探针自己冷启动服务。
6. **安装器幂等标记用"子串唯一"的编码**：M4 用 `znogguo`（已验证在合并短语表中唯一；M3 的 `zzuhi` 曾因子串误命中 `dangzzuhi` 造成 5 项误报，后改精确整行匹配）。测试侧统一用 `Get-LineCount`（`(?m)^行$` 整行匹配，CRLF 容忍）。
7. **user 级组件安装器可行**：语法组件不需要管理员（只写 `%APPDATA%` + 用注册表里的 InstallDir 调 WeaselDeployer），配合 HKCU 卸载项即可在"设置→应用"中移除。
8. 384 MB `.gram` 的 LZMA 压缩率仅 ~19%（418→312 MB），构建约 3 分钟；模型分发体积基本就是"半压缩"状态，未来若加大模型应考虑分卷/按需下载。

---

## 4. 测试后实机状态（= 方案 A 最终形态）

- `E:\IME\WeaselM1` = `0.18.0.0-m5` 基础包（install-log：m2/m3 present、`m4_custom_phrase=present`、`deploy_exit=0`）。
- `%APPDATA%\Rime`：`wanxiang-lts-zh-hans.gram` 384 MB + M4 语法配置（`grammar-install-log.txt: config=updated, deploy_exit=0`）+ `.pre-grammar` 备份；`custom_phrase.txt` 996,549 B（与测试前 996,553 B 仅差头部 4 空行，别名齐全，M4 两条各 1 次）。
- `WeaselServer` 未驻留（TSF 首键自动拉起）。
- 回滚：语法组件用"设置→应用"卸载或 `%APPDATA%\Rime\uninstall-grammar.exe`；整体回滚用 `ime-m5/logs/m5-install-test-backup/` 覆盖 `%APPDATA%\Rime` 后重新部署。

## 5. 复跑方式

```powershell
# 管理员 PowerShell 中：
powershell -NoProfile -ExecutionPolicy Bypass -File E:\WorkBuddyData\2026-12-31-10-48-41\ime-m5\scripts\install_test_m5.ps1
# 或右键管理员运行 E:\IME\run_m5_install_test.cmd
# 结果：ime-m5\logs\install-test-m5.{json,log} / install-test-m5-exit.log
```

注意：测试会完整地装/卸 4 次并各跑一次 28 项实机探针（全程约 7 分钟，期间探针窗口会自动接收输入，**请勿操作键鼠**）；结束状态 = M5 基础 + 万象语法组件。
