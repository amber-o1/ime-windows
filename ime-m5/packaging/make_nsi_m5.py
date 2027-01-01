#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Create ime-m5/packaging/install-m5.nsi from ime-m3/packaging/install-m3.nsi."""
import shutil
from pathlib import Path

SRC = Path(r"E:\WorkBuddyData\2026-12-31-10-48-41\ime-m3\packaging\install-m3.nsi")
DST = Path(r"E:\WorkBuddyData\2026-12-31-10-48-41\ime-m5\packaging\install-m5.nsi")
t = SRC.read_text(encoding="utf-8-sig")

reps = [
    ("; ime-windows M3 installer (derived from Weasel output/install.nsi, ime-m1 install-m1.nsi, ime-m2 install-m2.nsi, GPL-3.0)\n; Build: makensis /DWEASEL_VERSION=0.18.0 /DWEASEL_BUILD=0 /DPRODUCT_VERSION=0.18.0.0-m3 install-m3.nsi",
     "; ime-windows M5 base installer (= M3 runtime + M4 quick fixes; grammar model ships as optional component; GPL-3.0)\n; Build: makensis /DWEASEL_VERSION=0.18.0 /DWEASEL_BUILD=0 /DPRODUCT_VERSION=0.18.0.0-m5 install-m5.nsi"),
    ('  !define PRODUCT_VERSION "0.18.0.0-m3"', '  !define PRODUCT_VERSION "0.18.0.0-m5"'),
    ('Name "${APP_NAME} ${WEASEL_VERSION} (M3)"', 'Name "${APP_NAME} ${WEASEL_VERSION} (M5)"'),
    ('VIAddVersionKey /LANG=2052 "Comments" "基于 Rime / Weasel 的 Windows 中文输入法发行版（M3，含规则/生成修复）"',
     'VIAddVersionKey /LANG=2052 "Comments" "基于 Rime / Weasel 的 Windows 中文输入法发行版（M5，M3+M4 修复；语法模型为可选组件）"'),
    ('''  SetOutPath "$INSTDIR\\preset\\m3-fix"
  File /r "stage\\preset\\m3-fix\\*.*"
  SetOutPath "$INSTDIR"
''',
     '''  SetOutPath "$INSTDIR\\preset\\m3-fix"
  File /r "stage\\preset\\m3-fix\\*.*"
  SetOutPath "$INSTDIR\\preset\\m4-fix"
  File /r "stage\\preset\\m4-fix\\*.*"
  SetOutPath "$INSTDIR"
'''),
    ('''  DetailPrint "M3 rule fixes: dict=$R1 en_mixed=$R2 custom_phrase=$R3"

  DetailPrint "Deploying Rime schemas''',
     '''  DetailPrint "M3 rule fixes: dict=$R1 en_mixed=$R2 custom_phrase=$R3"

  ; ---- M4 quick fixes: idempotent alias append (marker znogguo is substring-unique) ----
  DetailPrint "Applying M4 quick fixes..."
  StrCpy $R0 "no_custom_phrase"
  ${If} ${FileExists} "$APPDATA\\Rime\\custom_phrase.txt"
    StrCpy $R0 "present"
    nsExec::ExecToStack 'cmd /c findstr /C:"znogguo" "$APPDATA\\Rime\\custom_phrase.txt" >nul'
    Pop $2
    Pop $3
    ${If} $2 != 0
      nsExec::ExecToStack 'cmd /c type "$INSTDIR\\preset\\m4-fix\\custom_phrase_m4_add.txt" >> "$APPDATA\\Rime\\custom_phrase.txt"'
      Pop $4
      Pop $5
      ${If} $4 == 0
        StrCpy $R0 "appended"
      ${Else}
        StrCpy $R0 "append_failed"
      ${EndIf}
    ${EndIf}
  ${EndIf}
  DetailPrint "M4 quick fixes: custom_phrase=$R0"

  DetailPrint "Deploying Rime schemas'''),
    ('  FileWrite $R4 "m3_custom_phrase=$R3$\\r$\\n"\n  FileWrite $R4 "deploy_exit=$1$\\r$\\n"',
     '  FileWrite $R4 "m3_custom_phrase=$R3$\\r$\\n"\n  FileWrite $R4 "m4_custom_phrase=$R0$\\r$\\n"\n  FileWrite $R4 "deploy_exit=$1$\\r$\\n"'),
]
for a, b in reps:
    if a not in t:
        raise SystemExit("PATTERN NOT FOUND:\n" + a[:200])
    t = t.replace(a, b, 1)
DST.parent.mkdir(parents=True, exist_ok=True)
DST.write_text(t, encoding="utf-8-sig", newline="\r\n")
print("written", DST, DST.stat().st_size)
