# M3 发行版与安装验收报告（ime-windows 0.18.0.0-m3）

- 日期：2027-01-01
- 范围：把 M3 规则/生成修复纳入发行版（打包 + 管理员端到端安装测试 + 实机验收）；不改 Weasel / Rime C++ 源码。
- 证据：
  - `ime-m3/logs/install-test-m3.{json,log}`、`install-test-m3-exit.log`
  - `ime-m3/logs/verify-state-m3.json`（对 5 项检查脚本误报的精确复算）
  - `ime-m3/logs/live-rule-fix-probe-after-m3-install.json`、`live-rule-fix-probe-m3.json`
  - `ime-m3/dist/build-info.json`、`SHA256SUMS.txt`、`makensis.log`
  - `ime-m3/logs/m3-install-test-backup/`（测试前备份）

## 1. 安装包

| 项目 | 值 |
|---|---|
| 产物 | `ime-m3/dist/ime-windows-0.18.0.0-m3-setup.exe` |
| 大小 | 23,925,308 B |
| sha256 | `73c66ac3c2b934ff4859a3b3abc650e06340f17c65263acc198c9e1fc1d1c2c4` |
| payload | 251 文件 / 86,535,193 B（M2 为 246 / 84,542,271） |
| 相对 M2 变更 | preset 内置 M3 修复（`rime_ice.dict.yaml` 导入 `en_mixed`、`en_mixed.dict.yaml`、`custom_phrase.txt` 含 M2+M3 别名共 58,926 行）；新增 `preset/m3-fix/{rime_ice.custom.yaml,rime_ice.dict.yaml,en_mixed.dict.yaml,custom_phrase_m3_add.txt}`；M3 版 `README.txt` / `THIRD-PARTY-NOTICES.md`；`install-log.txt` 增 `m3_dict`、`m3_en_mixed`、`m3_custom_phrase` |
| 构建 | `ime-m3/packaging/build_installer.py` + `install-m3.nsi`（NSIS 3.10，`/DPRODUCT_VERSION=0.18.0.0-m3`） |

### 安装器新增的 M3 幂等升级逻辑

1. `rime_ice.custom.yaml`：沿用 M2 步骤（缺失才复制；M3 配置与 M2 相同）。
2. `rime_ice.dict.yaml`：若已有文件不含 `en_mixed` 标记 → 用 `preset\m3-fix\rime_ice.dict.yaml` 覆盖；不存在则复制；日志 `m3_dict=installed|present`。
3. `en_mixed.dict.yaml`：不存在 → 从 `preset\m3-fix` 复制；日志 `m3_en_mixed=installed|present`。
4. `custom_phrase.txt`：若已有且不含 M3 标记行 `组织<TAB>zzuhi` → 用 `cmd /c type >>` 追加 `custom_phrase_m3_add.txt`（4 缩写 + 58,857 条错拼别名，994,716 B）；日志 `m3_custom_phrase=appended|present`。
5. 随后执行 `WeaselDeployer.exe /deploy`（重建 `rime_ice` 词典/表）。

## 2. 管理员端到端安装测试

执行：用户管理员运行 `E:\IME\run_m3_install_test.cmd`（`ime-m3/scripts/install_test_m3.ps1`，原地升级 `E:\IME\WeaselM1`），总耗时约 67 s。

| 阶段 | 结果 |
|---|---|
| 0 预检 | 备份到 `logs/m3-install-test-backup/`；模拟 M2 旧用户：`custom_phrase.txt`=1,800 B、`rime_ice.dict.yaml`=原始 1,407 B（无 en_mixed）、无 `en_mixed.dict.yaml`（`yaml_exists=True`） |
| A 静默安装（升级） | exit 0，**8.7 s**；`product_version=0.18.0.0-m3`、`m2_custom_yaml=skipped_existing`、`m2_custom_phrase=present`、**`m3_dict=installed`、`m3_en_mixed=installed`、`m3_custom_phrase=appended`**、`deploy_exit=0`；用户短语 **996,516 B**（原 1,800 + 994,716）、无 BOM；dict 含 `en_mixed`、`en_mixed.dict.yaml` sha 与源一致 |
| B 静默卸载 | exit 0；安装目录/系统 DLL/注册表/快捷方式清除；保留 `%APPDATA%\Rime`（压缩包、dict、en_mixed、短语均在） |
| C 重装 | exit 0，**10.5 s**；**`m3_dict=present`、`m3_en_mixed=present`、`m3_custom_phrase=present`**（幂等，短语仍 996,516 B） |
| D 实机探针 | **26/26**（5 条 M2 回归、4 条缩写、3 条错拼别名、2 条句内小写英文、5 条技术词、7 条中文对照） |

- 最终重跑结果：**50/50 项检查全部通过，exit=0**（`logs/install-test-m3.json`，start 11:31:42 → finish 11:32:43；`install-test-m3-exit.log` = 0）。
- 首轮 45/50 的 5 项失败均为测试脚本子串计数 bug（功能数据全部正确），已在重跑前修正并记录：

| 首轮失败项 | 原因 | 修正 |
|---|---|---|
| `preset_m2_phrase_has_aliases` | `Get-Count '你好\tniho'` 把别名行 `你好\tnihoa` 也计为命中（2 次） | 精确整行匹配（`Get-LineCount`）= 1 |
| `preset_m3_phrase_has_markers` | `Get-Count 'zzuhi'` 命中 `党组织\tdangzzuhi`（2 次） | 精确整行 `组织\tzzuhi` = 1 |
| `user_phrase_appended_clean` | 同上两处子串误计（`alias_counts=[1,1,2,1,1]`、`m3_marker=2`） | 精确匹配：字节 996,516、无 BOM、5 别名各 1 次、两标记各 1 次 |
| `reinstall_idempotent` | 同上 | 精确匹配通过 |
| `uninstall_keeps_m3_fix` | 同上 | 精确匹配通过 |

- 脚本改动：`install_test_m3.ps1` 新增 `Get-LineCount`（正则整行匹配，CRLF 容错）替换所有标记/别名计数；状态 JSON 不再内嵌整份 preset 文本（2.2 MB→约 37 KB）。`logs/verify-state-m3.json` 为首轮后对真实文件的复算记录（5/5 true），重跑后 50/50 为其最终确认。
- 预设短语与用户短语文件字节差 4 B（996,512 vs 996,516）：仅原文件头部 4 个空行在打包去重时被压缩，别名内容与顺序一致（`diff` 仅 4 处空行差异）。

## 3. 测试结束后实机状态

- 安装：`E:\IME\WeaselM1`，`install-log.txt` 为 `product_version=0.18.0.0-m3`、`m3_dict=present`、`m3_en_mixed=present`、`m3_custom_phrase=present`、`deploy_exit=0`；`WeaselServer.exe` 运行中。
- 用户目录：`%APPDATA%\Rime\rime_ice.custom.yaml`（218 B）、`rime_ice.dict.yaml`（1,486 B，含 en_mixed）、`en_mixed.dict.yaml`（629 B）、`custom_phrase.txt`（996,516 B / 58,930 行）。
- 功能：测试内探针 26/26；前序 `M3-apply-report.md` 的延迟数据（compose p95 14.51 ms / commit 6.82 ms）与 `M3-stability.md` 的 soak/崩溃恢复结论同样适用于当前安装。

## 4. 回滚

- 安装包回滚：运行 `ime-m2/dist/ime-windows-0.18.0.0-m2-setup.exe`（M2 安装器不会移除 M3 新增的 `en_mixed.dict.yaml` 与短语别名；如需彻底回滚按下一条）。
- 配置回滚：用 `ime-m3/logs/live-backup-before-m3/` 的 4 个文件覆盖 `%APPDATA%\Rime`（`custom_phrase.txt` 1,800 B、`rime_ice.custom.yaml`、`rime_ice.dict.yaml`、`user.yaml`），删除 `en_mixed.dict.yaml`，停服务 → `/deploy` → 重启。

## 5. 遗留与后续

- 远端归档：分支 `m3` 与 tag `v0.18.0.0-m3` 已推送到 `https://github.com/amber-o1/ime-windows`（使用本机已注册为 amber-o1 的 SSH 密钥，无需 PAT）；`m2-offline` 未单独推分支，但其提交包含在 `m3` 历史中。
- 已知限制：2-编辑错拼（`znogguo`）、低频词错拼（`mingtianjia`→明天见权重低未收录）、同音长句 top1（需语法模型）、`mixed2-12/15` 用例输入本身有误；`xiuan→喜欢`、`docker→DOCKER` 等已声明的探针取舍。
- 安装测试已完成干净重跑（50/50）；`verify_install_state_m3.py` 保留为快速状态复核工具。
