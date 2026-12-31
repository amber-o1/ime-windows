# ime-m1 — M1 工作区（可安装发行版）

本目录是「PC 中文输入法」A 轨（Rime / Weasel，GPL-3.0）的 M1 产物：**可安装的 Rime 发行版**（`ime-windows 0.18.0.0-m1`），含 NSIS 安装包、rime-ice 预设、安装/卸载自测、Win32 密码框回归与许可证清单。

- 上游与工具链锁定见 `../ime-m0/upstream.lock.json`（含 `m1` 小节）。
- 结论与完整说明先读 `reports/M1-report.md`。

## 目录

```text
ime-m1/
  dist/
    ime-windows-0.18.0.0-m1-setup.exe   # 23.5MB 安装包（NSIS 3.10；x64+Win32；内置 rime-ice 预设）
    SHA256SUMS.txt / build-info.json / makensis.log
  packaging/
    build_installer.py                  # 暂存 stage/ 并调用 makensis 重建安装包
    install-m1.nsi                      # 安装/卸载脚本（基于 Weasel 上游 install.nsi 改写）
    assets/README.txt, THIRD-PARTY-NOTICES.md, licenses/WinSparkle-MIT.txt
    stage/                              # 暂存目录（构建产物，243 文件 / 84.5MB，可重建）
  scripts/
    run_install_test_admin.cmd          # 右键以管理员身份运行：安装→卸载→重装端到端测试
    install_test.ps1                    # 27 项检查，输出 logs/install-test.json/.log
    pw_edit_probe.ps1                   # 原生 ES_PASSWORD EDIT 密码框回归探针
    watch_probe.py                      # 50ms 粒度监视 rime_ice.userdb 写入
    ImeControl.ps1                      # TSF profile 激活
  reports/
    M1-report.md                        # 主报告
    M1-license-audit.md                 # 许可证与 rime-ice 数据来源清单
    M1-password-regression.md           # 密码框回归（M0 环境 + M1 安装后）
  logs/                                 # 测试原始证据（install-test.*、final-pw-probe.json、trace-*、watch-probe.json 等）
```

## 快速使用

```powershell
# 重建安装包（约 40s）
python packaging\build_installer.py

# 管理员端到端测试（约 40s；需右键“以管理员身份运行”，结果写到 logs\）
E:\IME\run_m1_install_test.cmd

# 静默安装 / 卸载示例
dist\ime-windows-0.18.0.0-m1-setup.exe /S /D=E:\IME\WeaselM1
E:\IME\WeaselM1\uninstall.exe /S

# 密码框回归
powershell -NoProfile -STA -ExecutionPolicy Bypass -File scripts\pw_edit_probe.ps1 -OutFile logs\pw.json
```

## 当前结论（摘要）

- 安装包：`ime-windows-0.18.0.0-m1-setup.exe`，sha256 `d0cb8d633b339008d911d2d517d32807895b4b53c56d64d3cd3637807a65fb52`；payload 243 文件 / 84.5MB（Weasel x64+Win32、librime 1.19.1、rime-ice 166 文件预设、OpenCC/essay 数据、8 份许可证）。
- 安装测试：**27/27 通过**（静默安装 13.3s、卸载清理、覆盖重装 15.5s；目录/DLL/注册表/快捷方式/TSF/服务/用户数据保留均校验）。
- 功能：安装后全新配置首次部署可正常出中文（`zhongguo `→`中国`）。
- 密码框：Win32 `ES_PASSWORD` EDIT 与 Chromium 密码框均零 TSF 事件、零候选、零 userdb 写入（同一进程内普通 EDIT 对照正常）。
- 已知环境限制：本机终端管控会移除新增的 Run 开机启动项（安装程序回读已写入，但外部实时值被清）；安装包未签名；GitHub fork 已改名为 `amber-o1/ime-windows`，本地分支 `m1-baseline` 已提交（`bd9aa14` + `ece38ff`），但连接器只读（403）且本机无法直连 github.com，远端推送待用 `E://IME//push_fork.cmd` 完成。
- 公开分发前法务开放项见 `reports/M1-license-audit.md` 第 4 节（腾讯词向量授权等 D1–D6）。
