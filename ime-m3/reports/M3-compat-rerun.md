# M3-0 兼容矩阵复跑（2027-01-01）

- 环境：小狼毫 `0.18.0.0-m2`（`E:\IME\WeaselM1`，二进制与 M1 相同，仅 Rime 用户配置为 M2 修复版）。
- 方法：沿用 M0 `ime-m0/scripts/ime_app_probe.ps1`（真实 `SendInput` + `Win+Space` 切小狼毫 + 候选窗探测 + 读回），另外为 Windows Terminal 增加 `ime-m3/scripts/wt_probe.ps1`（`wt.exe --title <tag> ...` 启动，读回同 M0）。本机验证 `wt.exe` 确实启动 `WindowsTerminal.exe` 进程。
- 输入统一用 `zhonggu `（M2 别名修复项）或 `zhongguo `，同时回归 M2 修复在真实应用中的行为。
- 证据：`ime-m3/logs/matrix/*.json`。
- 说明：本轮未复跑提升权限记事本（需要 UAC 交互）：Weasel 二进制未变（M1→M2 仅配置与打包），M0 已通过的提升权限窗口证据仍适用；如需要可再让用户运行一次管理员探针。

| 应用 / 场景 | 激活（Win+Space 次数） | 候选窗 | 读回 | 结论 |
|---|---|---|---|---|
| 记事本 Win11（`zhonggu `） | 6 | observed（182,223–569,272） | `中国` | ✅ 通过（同时验证 M2 别名） |
| Chrome 本地 textarea（`zhonggu `） | 3 | observed | `中国`（剪贴板） | ✅ 通过 |
| Microsoft Edge 本地 textarea（`zhonggu `） | 3 | observed | `中国`（剪贴板） | ✅ 通过 |
| conhost 终端 PowerShell 5.1 Read-Host（`zhongguo `） | 3 | 激活阶段 | `\x1a\x1a中国`（前缀为探针切换输入法时的 Ctrl+Z 撤销字符残留，提交内容为 `中国`） | ✅ 通过（probe 残留字符非 IME 问题） |
| Windows Terminal `wt.exe`（`zhonggu `） | 3 | 激活阶段 | `\x1a\x1a中国`（同上） | ✅ **通过（补齐 M0 的 wt 宿主端到端未闭环项）** |
| Chrome 密码框（`zhongguo `） | 3 | 全程不可见（预期） | 密码域值为字面量 `zhongguo%20`（即 `zhongguo `），无组合、无候选、无中文 | ✅ 通过（行为与 M0/M1 一致） |
| 记事本（提升权限） | — | — | 未复跑（见上说明，M0 通过证据仍然有效） | ⏸ 未复跑 |
| Word / WPS、VS Code | — | — | 本机未安装 | ⛔ 不可测 |
| 设置搜索 UWP、RDP、多屏混合 DPI、DirectInput 游戏 | — | — | 无环境/超出范围 | ⛔ 不可测 |

## 结论

- 自动化可覆盖的 6 个场景（记事本、Chrome、Edge、conhost、Windows Terminal、Chrome 密码框）在 M2 配置下全部符合预期；**wt 宿主端到端从“待复核”转为通过**。
- 兼容矩阵中仍开放：提升权限窗口复跑（可选，需 UAC）、Word/WPS/VS Code（未安装）、UWP/RDP/多屏（无环境）。
