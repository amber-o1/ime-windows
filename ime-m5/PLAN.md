# M5 计划与交付（方案 A：万象语法模型作可选组件）

用户决策（2027-01-01）：**方案 A**——基础发行版不带语法模型；`wanxiang-lts-zh-hans.gram`（384 MB，CC-BY-4.0）作为**独立可选组件安装包**分发；M5 打包与端到端测试一并完成。

## 范围

| 编号 | 项 | 状态 |
|---|---|---|
| M5-1 | 基础安装包 `ime-windows-0.18.0.0-m5-setup.exe`（= M3 运行时 + M2/M3/M4 修复，不含语法模型） | ✅ 23,922,956 B，sha256 `6a757596…e149e` |
| M5-2 | 语法组件安装包 `ime-windows-0.18.0.0-m5-grammar-wanxiang-setup.exe`（384 MB 模型 + 配置合并 + 部署 + 卸载器） | ✅ |
| M5-3 | 端到端管理员测试（模拟 M3 旧用户 → 基础安装 → 语法组件 → 基础卸载/重装 → 语法卸载/重装，各阶段 28 项实机探针） | ✅ |
| M5-4 | 文档/声明/锁文件/归档推送 | ✅ |

## 安装器行为

**基础包**（升级已有用户时）：
- 幂等：m2/m3 标记（`zzuhi` 等）已存在则跳过；新增 m4 步骤——`custom_phrase.txt` 无 `znogguo` 标记则追加 `preset\m4-fix\custom_phrase_m4_add.txt`（标记子串在合并表中唯一）；install-log 记 `m4_custom_phrase=appended|present|no_custom_phrase`。
- **不改动语法配置**（不写 `grammar/*` 键、不删除 `.gram`），已装语法组件的用户升级基础包后语法保持开启。

**语法组件包**（无需管理员，RequestExecutionLevel user）：
- 复制 `wanxiang-lts-zh-hans.gram` 到 `%APPDATA%\Rime`；
- 配置合并：`rime_ice.custom.yaml` 已含 `grammar/language` → skip（`already_grammar`）；由 ime-windows 管理（含 `# ime-windows` 头）→ 备份为 `.pre-grammar` 后写入 M4 语法配置（`updated`）；**用户自管文件不动**（`unmanaged_skipped`，见 NOTICE 手工加键说明）；
- 读取注册表 InstallDir 找到 WeaselDeployer `/deploy`；写 `%APPDATA%\Rime\grammar-install-log.txt`；
- 注册 HKCU 卸载项 + `%APPDATA%\Rime\uninstall-grammar.exe`；卸载恢复 `.pre-grammar` 备份、删 `.gram`、重新部署。

## 验收

- 安装测试 `ime-m5/scripts/install_test_m5.ps1`（管理员运行，或提权后由 agent 执行）各阶段全部检查 PASS、4×28 探针全过。
- 测试结束实机状态 = M5 基础 + 万象语法组件（与用户选定方案一致）。
