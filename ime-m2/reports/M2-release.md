# M2 发行版与实机验收报告（ime-windows 0.18.0.0-m2）

- 日期：2027-01-01
- 范围：把 M2 规则/生成修复纳入发行版（安装包 + 实机应用 + 端到端测试）；不改 Weasel / Rime C++ 源码。
- 证据文件：
  - `ime-m2/logs/install-test-m2.json`、`install-test-m2.log`、`install-test-m2-exit.log`
  - `ime-m2/logs/live-rule-fix-probe.json`（应用后）、`live-rule-fix-probe-after-m2-install.json`（安装测试后）
  - `ime-m2/logs/live-backup-before-rule-fix/`（实机应用前备份）、`ime-m2/logs/m2-install-test-backup/`（升级测试前备份）
  - `ime-m2/dist/build-info.json`、`SHA256SUMS.txt`、`makensis.log`

## 1. 安装包

| 项目 | 值 |
|---|---|
| 产物 | `ime-m2/dist/ime-windows-0.18.0.0-m2-setup.exe` |
| 大小 | 23,535,361 B |
| sha256 | `65243399abd2b47a1ec472c5be09a923341e8b3f5ff01e827c64b78acd7cb272` |
| payload | 246 文件 / 84,542,271 B（M1 为 243 / 84,540,199） |
| 相对 M1 变更 | +`preset/rime-ice/rime_ice.custom.yaml`、+`preset/m2-fix/{rime_ice.custom.yaml,custom_phrase_m2.txt}`；preset `custom_phrase.txt` 内置 5 别名；M2 版 `README.txt` / `THIRD-PARTY-NOTICES.md`（含 M2 配置来源与分支 `m2-offline`）；`install-log.txt` 增 `m2_custom_yaml`、`m2_custom_phrase` |
| 构建 | `ime-m2/packaging/build_installer.py` + `install-m2.nsi`（NSIS 3.10，`/DPRODUCT_VERSION=0.18.0.0-m2`） |

### 安装器中的 M2 修复逻辑（幂等）

1. 新用户（`%APPDATA%\Rime\rime_ice.schema.yaml` 不存在）：整目录复制 `preset\rime-ice`（已含修复）。
2. 所有用户：若 `%APPDATA%\Rime\rime_ice.custom.yaml` 不存在 → 从 `preset\m2-fix` 复制（已有则跳过 `skipped_existing`，不覆盖用户自定义）；
   `custom_phrase.txt` 已存在且不含标记 `jintiantianqihenha` → 用 `cmd /c type >>` 追加 5 行（`appended`），已含则 `present`（不重复追加）。
3. 随后执行 `WeaselDeployer.exe /deploy`，日志记录 `m2_custom_yaml` / `m2_custom_phrase`。

## 2. 实机应用（2026-12-31 18:40，首次）

- 备份 `logs/live-backup-before-rule-fix/` → 写入 `%APPDATA%\Rime\rime_ice.custom.yaml`、追加 `custom_phrase.txt` → 停服 → `/deploy` 237s exit 0 → 编译产物 `switches[3] reset: 0`、`translator/max_sentences: 3`。
- 实机探针（WinForms 文本框 + TSF 注入，字母后空格提交）**12/12**：5 条修复（zhonggu→中国、beijin→北京、niho→你好、nihap→你好、jintiantianqihenha→今天天气很好）+ 7 条对照（ha→哈、gu→古、ho→后、pinggu→评估、hao→好、pingguo→苹果、nihao→你好）。

## 3. 管理员端到端安装测试（2027-01-01 09:08，41/41）

执行：`E:\IME\run_m2_install_test.cmd`（管理员运行 `ime-m2/scripts/install_test_m2.ps1`，原地升级 `E:\IME\WeaselM1`）。

| 阶段 | 结果 |
|---|---|
| 0 预检 | 备份当前修复文件到 `logs/m2-install-test-backup/`，并模拟 M1 旧用户（移除 yaml、恢复 1708 B 原始短语） |
| A 静默安装 | exit 0，**17.2 s**；`product_version=0.18.0.0-m2`、`m2_custom_yaml=installed`、`m2_custom_phrase=appended`、`deploy_exit=0`；用户短语 1708+92=**1800 B**、无 BOM、5 别名各出现 1 次；`rime_ice.custom.yaml` sha256 与源一致（`e2c41be5…c3c9c`）；编译产物 `max_sentences: 3`、emoji `reset: 0`；卸载项版本 m2、TSF/快捷方式/服务正常 |
| B 静默卸载 | exit 0；安装目录、系统 DLL、注册表、快捷方式、Run 值均清除，服务停止；**保留** `%APPDATA%\Rime`（含 M2 修复文件，1800 B） |
| C 重装 | exit 0，**8.8 s**；`m2_custom_yaml=skipped_existing`、`m2_custom_phrase=present`；用户短语仍 1800 B、标记 1 次（**幂等**） |
| D 实机探针 | **12/12**（`logs/live-rule-fix-probe-after-m2-install.json`） |

校验项共 41 项全部通过：安装/卸载/重装退出码与文件完整性、注册表与卸载项（`DisplayVersion=0.18.0.0-m2`）、系统 DLL 哈希、快捷方式、TSF 注册、部署产物、M2 preset 内容（yaml 哈希、短语别名各 1 次）、升级分支（installed/appended）、幂等分支（skipped_existing/present）、卸载保留用户修复、实机探针 12/12。

## 4. 测试结束后实机状态

- 安装：`E:\IME\WeaselM1`，`install-log.txt` 为 `product_version=0.18.0.0-m2`、`m2_custom_yaml=skipped_existing`、`m2_custom_phrase=present`、`deploy_exit=0`；TSF 服务与 `WeaselServer.exe` 运行中。
- 用户目录：`%APPDATA%\Rime\rime_ice.custom.yaml`（506 B，sha256 `e2c41be5…c3c9c`）、`custom_phrase.txt` 1800 B（原 1708 + 5 行 92 B）。
- 说明：宿主机策略会移除安装器写入的 `HKLM\...\Run\WeaselServer`（本机既有环境限制，`install-log` 的 `run_value_written` 已记录安装时写入成功）；打字时 TSF 会自动拉起服务。

## 5. 回滚

- 配置回滚：删除 `%APPDATA%\Rime\rime_ice.custom.yaml`，用 `logs/live-backup-before-rule-fix/custom_phrase.txt` 覆盖当前短语文件，运行 `WeaselDeployer.exe /deploy` 并重启服务。
- 安装包回滚：运行 `ime-m1/dist/ime-windows-0.18.0.0-m1-setup.exe`（不会移除用户目录中的修复文件，如需彻底回滚再执行上一步）。

## 6. 遗留与后续

- 冻结的 M1 安装包（23,531,277 B sha256 `d0cb8d63…fb52`）未改动；M2 为其超集。
- M2 归档位于本地 git 分支 `m2-offline`（`ime-m0/upstream/weasel`），**未推远端**；推送需用户提供新的 fine-grained PAT。
- 未做：小写英文混输识别、同音长句 top1 重排、神经重排模型集成（M3 议题）。
