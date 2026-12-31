# M1 密码框回归：Win32 原生密码 EDIT 控件

- 日期：2026-12-31 16:28（最终一次运行）
- 脚本：`ime-m1/scripts/pw_edit_probe.ps1`（独立进程、STA、WinForms 宿主，`UseSystemPasswordChar = true`）
- 证据：`ime-m1/logs/pw-edit-probe.json`、`ime-m1/logs/trace-pw/powershell_exe-28284.tsv`

## 结论

**通过**：在 Win32 原生密码 EDIT 控件（`ES_PASSWORD`）中，Windows 不会把键盘事件交给 Weasel TSF 文本服务——密码阶段的 TSF 埋点事件为 **0**，候选窗全程不出现，输入保持字面拼音 `zhongguo `，Rime 用户词库数据文件无任何写入。同一进程、同一线程内紧接着在普通 EDIT 控件中输入 `zhongguo ` 可正常上屏“中国”，证明输入法处于激活状态。**无需修改 Weasel 代码**。

## 方法

同一 WinForms 窗体放置两个 TextBox：

| 控件 | 读到的 Win32 控件信息 |
|---|---|
| `tbNormal`（对照） | `class=WindowsForms10.EDIT.app.0.3eb642e_r12_ad1; style=0x560100C0; es_password=0; password_char=0x0` |
| `tbPw`（被测） | `class=WindowsForms10.EDIT.app.0.3eb642e_r12_ad1; style=0x560100E0; es_password=1; password_char=0x2A ('*')` |

流程（单进程）：
1. `ITfInputProcessorProfileMgr::ActivateProfile` 激活小狼毫 → 向普通 EDIT 发送 `a` 探针，确认 `WeaselPanel` 出现（`probe_tries=0`）→ Esc 取消并清空；
2. 聚焦密码 EDIT，用 `SendInput` 逐键输入 `zhongguo`，随后空格；每键采样候选窗可见性，读回控件文本；
3. 读回后立即对 `%APPDATA%\Rime\rime_ice.userdb` 做快照（文件大小 + mtime + SHA-1，共享读方式读取 LevelDB 占用中的文件）；
4. 再聚焦普通 EDIT 输入 `zhongguo ` 作为阳性对照；
5. 服务端/TSF 均开启 `RimeWeaselTrace` 文件埋点（`TraceEnabled=1`），用时间戳把 trace 切分为 `pre / PW / between / NORMAL` 四段。

## 结果

**控件文本**

| 阶段 | 结果 |
|---|---|
| 密码框输入 8 个字母后 | `zhongguo`（字面量，无组合） |
| 密码框再按空格后 | `zhongguo `（空格原样进入） |
| 密码框最终文本 | `zhongguo ` |
| 密码阶段候选窗 | `pw_cand_seen = false`，9 次采样均为 0 |
| 对照普通 EDIT 最终文本 | `中国`（`normal_cand_seen = true`，采样 1–8 为 1） |

**TSF 埋点（`logs/trace-pw/powershell_exe-28284.tsv`，166 条事件）**

| 时间窗 | 事件 |
|---|---|
| `pre`（激活 + `a` 探针 + Esc） | `tsf_ipc` 4、`tsf_cb` 6、`tsf_keytotal` 4、`tsf_edit` 4、`tsf_doedit` 4、`tsf_ensure` 4 |
| **`PW`（密码框 8 字母 + 空格 + 2 个稳定 tick）** | **0 条事件（任何类型都没有）** |
| `NORMAL`（对照普通 EDIT 输入 `zhongguo `） | `tsf_ipc` 18（9 键的按下/抬起，全部 9 个按下 `eaten=1`）、`tsf_cb` 27、`tsf_keytotal` 18、`tsf_edit` 18、`tsf_doedit` 18、`tsf_ensure` 18 |

即：密码框中的按键既没有进入 `_ProcessKeyEvent`，也没有产生任何到服务端的 IPC（`WeaselServer` 侧无对应 `srv_req`）；只有对照组按键进入 Weasel。机理与 M0 的 Chromium 密码框结论一致：Windows 对 `ES_PASSWORD` EDIT 控件禁用 TSF 键盘输入（等同宿主设置 `GUID_COMPARTMENT_KEYBOARD_DISABLED`），Weasel 在 `_IsKeyboardDisabled()` 之前就不会收到事件。

**Rime 用户词库快照（`userdb_before_pw` vs `userdb_after_pw`，对应密码阶段前后）**

| 文件 | 结论 |
|---|---|
| `000834.ldb`、`000836.ldb` | 大小/mtime/SHA-1 完全一致 |
| `000837.log`（LevelDB 活动日志）、`CURRENT`、`MANIFEST-000835`、`LOCK`、`LOG.old` | 一致 |
| `LOG`（LevelDB 文本诊断日志，非用户数据） | 0 → 289 字节；内容为 `Recovering log #833 ... Level-0 table #836: 169 bytes OK`（前序探针/对照触发的前台写入轮转，与密码输入无关） |

**结论：密码阶段没有任何用户词库数据写入。** 作为参照，对照组在普通 EDIT 上屏“中国”会正常触发学习写入（在下一次快照中可见 `000837.log` 变化），这是共享词库的预期行为。

## 与 Chromium 密码框的关系

- M0（`ime-m0/reports/M0-etw-baseline-addendum.md` §7.2）已证明 Chromium 密码域：零 IPC、零学习、密码框保持字面量。
- 本次证明 Win32 原生 `ES_PASSWORD` EDIT 同样成立。
- 两者共同覆盖“标准密码控件”路径：**宿主/系统层禁用 TSF**，不依赖 Weasel 的业务判断。

## 未覆盖与建议

1. 第三方自绘密码框（浏览器 input 由 Chromium 处理已覆盖；但银行客户端、部分 Qt/Electron 自绘登录框若不使用标准密码控件且不主动禁用 TSF，仍可能弹候选并学习）。建议纳入长期回归清单，并对 Top 应用逐个抽查。
2. 本次测试用 WinForms TextBox（底层即 Win32 `EDIT` + `ES_PASSWORD`）与同一进程内的普通 EDIT 作对照；未在原生 Win32 对话框（如 `MSCTF` 示例）中单独复测。
3. 建议把 `pw_edit_probe.ps1` 保留为每次 Weasel 升级后的固定回归脚本；它把前后 userdb 快照直接写进结果 JSON，可自动判定。


---

## 补测：M1 安装包安装后的复测（全新用户配置）

- 时间：2026-12-31 17:02–17:07
- 环境：由 `ime-windows-0.18.0.0-m1-setup.exe` 安装的 `E://IME//WeaselM1`（安装程序已注册 TSF DLL）；`%APPDATA%\Rime` 为安装程序全新复制并部署的 rime-ice（旧 M0 用户数据已移至 `ime-m1/logs/userdata-backup-m0`）。
- 脚本：同一 `pw_edit_probe.ps1`，新增两项稳健性/诊断处理：
  1. 新 server 会话首键后，Weasel 会显示约 1.2s 自动隐藏的 schema 提示（同为 `WeaselPanel` 类窗口），会污染“候选窗是否可见”的判定；探针在激活探针阶段按 Esc 后等待该面板隐藏（最多 25 tick）再进入密码阶段（本次实测 12 tick ≈ 840ms）。
  2. 额外记录 Esc 后 / 切换焦点时面板状态与矩形。
- 证据：`logs/final-pw-probe.json`、`logs/trace-pw-final/powershell_exe-14376.tsv`、`logs/watch-probe.json`、`scripts/watch_probe.py`（50ms 粒度 userdb 文件大小监视器）。

结果：

| 项目 | 结果 |
|---|---|
| 密码控件 | `class=WindowsForms10.EDIT...; style=0x560100E0; es_password=1; password_char=0x2A` |
| 密码阶段候选窗 | 9/9 采样均为不可见（`pw_cand_seen=false`） |
| 密码框文本 | `zhongguo` → `zhongguo `（字面量，空格原样进入） |
| 对照普通 EDIT | `normal_cand_seen=true`，输出 `中国` |
| TSF 埋点（143 条） | PW 阶段 **0 条**；pre 阶段 `tsf_ipc` 4 / `tsf_cb` 6；NORMAL 阶段 `tsf_ipc` 18 / `tsf_cb` 27 等 |
| userdb（PW 前后快照） | 7/7 文件大小/mtime/hash 一致（`000006.log` 1296 字节未变） |
| userdb（外部 50ms 监视） | 仅在普通框提交“中国”后 180ms 出现一次 +68 字节追加（normal_end 5.17s → 写入 5.35s）；密码窗口 2.92–4.01s 内无任何变化 |

结论：**安装后的 M1 发行版上复测通过**，与 M0 环境（`logs/pw-edit-probe.json`）结论一致；同时验证了全新配置下 rime-ice 首次部署后可正常出中文（对照框 `中国`）。

说明：此前一次安装后试跑（`logs/postinstall-probe*.json`）的 `pw_samples` 全为 1，是因为该次运行恰好捕获到新会话首键的 schema 提示 toast（~1.2s 自动隐藏），与密码按键无关（同一次运行的 PW 阶段 TSF 事件同样为 0、密码框文本为字面量）；探针加入“等待提示消失”后该假阳性不再出现。
