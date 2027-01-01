import json
from pathlib import Path

src = Path(r"E:\WorkBuddyData\2026-12-31-10-48-41\ime-m3\packaging\assets\THIRD-PARTY-NOTICES.md")
dst = Path(r"E:\WorkBuddyData\2026-12-31-10-48-41\ime-m5\packaging\assets\THIRD-PARTY-NOTICES.md")
t = src.read_text(encoding="utf-8")
reps = [
    ("（ime-windows M3）", "（ime-windows M5）"),
    ("`ime-windows 0.18.0.0-m3`", "`ime-windows 0.18.0.0-m5`"),
    ("本 M3 构建仅用于内部测试与授权评估", "本 M5 构建仅用于内部测试与授权评估"),
    ("分支 `m3`（含 `m2-offline`、`m1-baseline`）", "分支 `m4`/`m5`（含 `m3`、`m2-offline`、`m1-baseline`）"),
    ("| M3 规则/生成修复配置 | `custom_phrase` 别名表（4 缩写 + 自动生成的 1-编辑错拼别名 58,861 条，源数据派生自 rime-ice 词库与权重）、`en_mixed.dict.yaml`（20 个小写英文技术词）、`rime_ice.dict.yaml` 导入项 | 本项目自写/派生配置，随 rime-ice 以 GPL-3.0 分发 | 本仓库 `ime-m3/fix/`（生成器 `ime-m3/scripts/build_typo_aliases.py`） |",
     "| M3 规则/生成修复配置 | `custom_phrase` 别名表（4 缩写 + 自动生成的 1-编辑错拼别名 58,861 条，源数据派生自 rime-ice 词库与权重）、`en_mixed.dict.yaml`（20 个小写英文技术词）、`rime_ice.dict.yaml` 导入项 | 本项目自写/派生配置，随 rime-ice 以 GPL-3.0 分发 | 本仓库 `ime-m3/fix/`（生成器 `ime-m3/scripts/build_typo_aliases.py`） |\n| M4 快速修正配置 | `custom_phrase.txt` 追加的 2 条精确编码别名（`明天见/mingtianjia`、`中国/znogguo`） | 本项目自写配置，随 rime-ice 以 GPL-3.0 分发 | 本仓库 `ime-m4/fix/custom_phrase_m4_add.txt` |\n| wanxiang 语法模型（可选组件，独立安装包） | `wanxiang-lts-zh-hans.gram`（384 MB，来源 amzxyz/RIME-LMDG release `LTS`） | **CC-BY-4.0**（署名；作者声明语料为约 32–48 GB 混合网络语料，第三方语料权属未在上游完整披露，再分发前需法务复核） | https://github.com/amzxyz/rime-wanxiang-data |"),
]
for a, b in reps:
    if a not in t:
        raise SystemExit("PATTERN NOT FOUND: " + a[:80])
    t = t.replace(a, b, 1)
dst.write_text(t, encoding="utf-8", newline="\n")
print("written", dst, dst.stat().st_size)
