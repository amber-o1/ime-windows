# M5 发行版与验收

日期：2027-01-01。方案 A：基础包 + 万象语法模型可选组件。

## 1. 交付物（`ime-m5/dist/`）

| 文件 | 大小 (B) | sha256 | 内容 |
|---|---|---|---|
| `ime-windows-0.18.0.0-m5-setup.exe` | 23,922,956 | `6a757596459224651001c3b4451f7ecbec0268b95a27aa9de8f356e34a9e149e` | Weasel 0.18.0 + rime-ice + M2/M3/M4 修复（**无语法模型**）；252 文件 / 86,533,775 B；eval-v2.1 144/163 |
| **`ime-windows-0.18.0.0-m5-allinone-setup.exe`**（三合一，2027-01-01 19:59 追加） | 336,505,992 | `2eb1d018333020f13d51b9d56ff976289ad63e1290151ac60f005e37870dc4b6` | 基础包 + 万象语法模型内置（259 文件 / 470.6 MB payload）：一次安装即最终形态，含与组件相同的幂等配置合并（备份 `.pre-grammar`）与卸载还原 |
| `ime-windows-0.18.0.0-m5-grammar-wanxiang-setup.exe` | 312,682,186 | `398ee2ab887240c3709d9fff4418d3f93056e6c97f98c04ff243688e3033bac4` | 可选组件：`wanxiang-lts-zh-hans.gram`（383,997,996 B，sha256 `f524299e…a742b`，CC-BY-4.0）+ 配置合并 + 部署 + 卸载器；装后 eval-v2.1 156/163 |

## 2. 端到端管理员测试（`ime-m5/scripts/install_test_m5.ps1`）

最终运行（18:13:26–18:20:17，6m51s）：**35/35 检查 PASS，exit=0**，四个阶段实机探针 **4×28/28**。

| 阶段 | 关键结果 |
|---|---|
| 0-pre 清场 | 卸载上一轮误装到 `C:\Program Files\Rime` 的基础包（NSIS `InstallDirRegKey` 缺失时默认目录；已改用 `/D=E:\IME\WeaselM1` 显式指定） |
| 0 模拟 M3 旧用户 | 备份实机用户数据到 `logs/m5-install-test-backup/`；短语 996,512 B、无 M4 别名、无 `.gram` |
| A 基础包静默安装（10.1 s） | `m4_custom_phrase=appended`、m2/m3 幂等 present、`deploy_exit=0`；短语 996,549 B 含 M4 别名各 1 次、无 BOM；编译产物**无 grammar 块**、`max_sentences: 3`、emoji `reset: 0`；卸载项（32 位视图）`0.18.0.0-m5`；探针 28/28 |
| B 语法组件静默安装（26.1 s） | `.gram` sha256 一致；管理 yaml 备份为 `.pre-grammar` 后写入 M4 语法配置（`config=updated`）；`deploy_exit=0`；编译产物含 `grammar:` 块（wanxiang、`max_homophones: 8`）；探针 28/28 |
| C 基础包卸载→重装 | 卸载等待整个 `$INSTDIR`（preset ~86 MB）删除完毕（NSIS 卸载器自复制后立即返回，需轮询）；用户数据/语法模型保留；重装幂等 `m4_custom_phrase=present`、语法配置未被触碰；探针 28/28 |
| D 语法组件卸载→重装 | 卸载删除 `.gram`、从 `.pre-grammar` 恢复配置（无 grammar 键）、探针 28/28；重装后回到语法开启、探针 28/28 |

测试要点（三轮迭代修掉的问题，均已固化在脚本里）：
1. NSIS 卸载器自复制后立即返回 → 所有"卸载完成"检查改为轮询（基础包等整个 INSTDIR 删完、语法组件等 `.gram` 删完）。
2. 卸载会清 `HKLM\Software\Rime`（32 位视图）→ 所有注册表读取/检查用 `Registry32`；基础安装显式 `/D=E:\IME\WeaselM1` 防止落到默认目录。
3. 测试脚本含中文字面量必须 UTF-8 **带 BOM**（否则 `-File` 按 ANSI 读、匹配全错）。
4. 卸载/重装竞态期间 TSF 注册可能被后到的清理动作注销 → 每次探针前 `Stop-Weasel` 并等清理完成。

## 3. 测试后实机状态

- `E:\IME\WeaselM1` = `0.18.0.0-m5` 基础包（install-log：m2/m3 present、`m4_custom_phrase=present`、`deploy_exit=0`）。
- `%APPDATA%\Rime`：`wanxiang-lts-zh-hans.gram`（384 MB）+ M4 语法配置（`grammar-install-log.txt: config=updated, deploy_exit=0`）+ `.pre-grammar` 备份；`custom_phrase.txt` 996,549 B（与测试前 996,553 B 仅差头部 4 空行，别名齐全）；`WeaselServer` 未运行（TSF 首次输入自动拉起）。
- 即：**与用户选定的方案 A 最终状态一致**（M5 基础 + 万象语法组件）。

## 4. 文档/声明

- `packaging/assets/README.txt`（M5 使用说明）、`THIRD-PARTY-NOTICES.md`（新增 M4 别名行与 wanxiang CC-BY-4.0 条目）、`assets/NOTICE-wanxiang.txt`（语法组件许可页：来源/sha256/CC-BY-4.0/语料权属提示/安装与卸载行为）。
- 管理员入口：`E:\IME\run_m5_install_test.cmd`。
