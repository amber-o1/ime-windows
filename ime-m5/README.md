# ime-m5 — 方案 A 发行版：基础包 + 万象语法模型可选组件

日期：2027-01-01。用户决策：**方案 A**（万象 LTS 语法模型作独立可选组件；基础包 = M3 + M4 快速修正，不带模型）。

## 交付物（`ime-m5/dist/`）

| 文件 | 大小 | sha256 | 说明 |
|---|---|---|---|
| `ime-windows-0.18.0.0-m5-setup.exe` | 23,922,956 B | `6a757596…e149e` | 基础包：Weasel 0.18.0 + rime-ice + M2/M3/M4 修复（无语法模型）；eval-v2.1 144/163 |
| `ime-windows-0.18.0.0-m5-grammar-wanxiang-setup.exe` | ~365 MB | 见 `dist/SHA256SUMS-grammar.txt` | 可选组件：wanxiang-lts-zh-hans.gram（384 MB，CC-BY-4.0）+ 配置合并 + 部署 + 卸载器；eval-v2.1 156/163 |

装好后整机状态与当前实机一致（M3+M4 配置 + 万象语法模型）。

## 结构

```text
ime-m5/
  PLAN.md / README.md
  packaging/
    build_installer.py           # 基础包 staging + makensis
    install-m5.nsi               # 基础包（= M3 nsi + m4-fix + m4_custom_phrase 日志）
    build_grammar_installer.py   # 语法组件 staging + makensis（384MB LZMA）
    install-m5-grammar.nsi       # 语法组件（user 级、幂等合并、HKCU 卸载项）
    assets/{README.txt, THIRD-PARTY-NOTICES.md, NOTICE-wanxiang.txt, licenses/}
    stage/                       # staging（构建产物，含 384MB 模型副本）
  scripts/
    install_test_m5.ps1          # 端到端管理员测试（0/A/B/C/D 五阶段）
    run_install_test_admin.cmd   # 管理员入口（也复制到 E:\IME\run_m5_install_test.cmd）
  dist/                          # 安装包 + SHA256SUMS + build-info
  logs/                          # 构建与测试日志
```

## 安装器行为速查

- **基础包升级已有用户**：幂等（m2/m3 标记跳过）；新增 m4 步骤——`custom_phrase.txt` 无 `znogguo` 标记则追加 2 条 M4 别名；install-log 增 `m4_custom_phrase=…`；**不碰语法配置**。
- **语法组件**（无需管理员）：复制 `.gram` → 合并配置（仅编辑 ime-windows 管理的 yaml；用户自管文件不动并提示手工加键）→ `WeaselDeployer /deploy` → 写 `grammar-install-log.txt` → 注册 HKCU 卸载项。卸载恢复 `.pre-grammar` 备份、删 `.gram`、重新部署。

## 端到端测试

`ime-m5/scripts/install_test_m5.ps1`（管理员）五阶段：
0. 备份实机 → 模拟 M3 旧用户（M3 yaml/词表、移除 `.gram`）；
A. 基础包静默安装（m4 追加、build 无 grammar、探针 28/28）；
B. 语法组件静默安装（gram sha256 校验、yaml/build 含 grammar、探针 28/28）；
C. 基础包卸载→重装（用户数据保留、幂等 present、语法保持，探针 28/28）；
D. 语法组件卸载（恢复备份、删模型，探针 28/28）→ 重装（回到语法开启，探针 28/28）。
结果：`logs/install-test-m5.{json,log}`、`install-test-m5-exit.log`。
