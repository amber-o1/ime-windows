; ime-windows M5 optional grammar model component (wanxiang LTS) installer. GPL-3.0 project; model CC-BY-4.0 (see NOTICE).
; Build: makensis /DPRODUCT_VERSION=0.18.0.0-m5 install-m5-grammar.nsi
Unicode true

!include "FileFunc.nsh"
!include "LogicLib.nsh"
!include "MUI2.nsh"

!ifndef PRODUCT_VERSION
  !define PRODUCT_VERSION "0.18.0.0-m5"
!endif

!define APP_NAME "ime-windows Grammar Model"
!define REG_UNINST_KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\ime-grammar-wanxiang"

Name "${APP_NAME} (Wanxiang LTS, ${PRODUCT_VERSION})"
OutFile "..\dist\ime-windows-0.18.0.0-m5-grammar-wanxiang-setup.exe"
InstallDir "$APPDATA\Rime"
RequestExecutionLevel user
SetCompressor /SOLID lzma

VIProductVersion "0.18.0.0"
VIAddVersionKey /LANG=2052 "ProductName" "${APP_NAME}"
VIAddVersionKey /LANG=2052 "Comments" "Optional octagram grammar model for ime-windows M5 (wanxiang-lts-zh-hans, CC-BY-4.0)"
VIAddVersionKey /LANG=2052 "CompanyName" "ime-windows (Rime/Weasel)"
VIAddVersionKey /LANG=2052 "FileDescription" "${APP_NAME} installer"
VIAddVersionKey /LANG=2052 "FileVersion" "${PRODUCT_VERSION}"

!insertmacro MUI_PAGE_LICENSE "stage\grammar\NOTICE-wanxiang.txt"
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_UNPAGE_FINISH
!insertmacro MUI_LANGUAGE "English"

Section "GrammarModel" SecMain
  InitPluginsDir
  SetOutPath "$PLUGINSDIR\grammar"
  File "stage\grammar\rime_ice.custom.yaml"
  File /oname=wanxiang-lts-zh-hans.gram "stage\grammar\wanxiang-lts-zh-hans.gram"

  DetailPrint "Copying grammar model (384 MB) to $APPDATA\Rime ..."
  SetOutPath "$APPDATA\Rime"
  CopyFiles /SILENT "$PLUGINSDIR\grammar\wanxiang-lts-zh-hans.gram" "$APPDATA\Rime\wanxiang-lts-zh-hans.gram"

  StrCpy $R7 "unchecked" ; size/sha verified by the test script (install_test_m5.ps1)

  ; ---- config merge (managed by ime-windows only) ----
  DetailPrint "Updating grammar configuration..."
  StrCpy $R0 "no_config"
  ${If} ${FileExists} "$APPDATA\Rime\rime_ice.custom.yaml"
    nsExec::ExecToStack 'cmd /c findstr /C:"grammar/language" "$APPDATA\Rime\rime_ice.custom.yaml" >nul'
    Pop $2
    Pop $3
    ${If} $2 == 0
      StrCpy $R0 "already_grammar"
    ${Else}
      nsExec::ExecToStack 'cmd /c findstr /C:"# ime-windows" "$APPDATA\Rime\rime_ice.custom.yaml" >nul'
      Pop $2
      Pop $3
      ${If} $2 == 0
        ; managed by ime-windows installers -> backup and replace
        nsExec::ExecToStack 'cmd /c copy /Y "$APPDATA\Rime\rime_ice.custom.yaml" "$APPDATA\Rime\rime_ice.custom.yaml.pre-grammar" >nul'
        Pop $4
        Pop $5
        nsExec::ExecToStack 'cmd /c copy /Y "$PLUGINSDIR\grammar\rime_ice.custom.yaml" "$APPDATA\Rime\rime_ice.custom.yaml" >nul'
        Pop $4
        Pop $5
        ${If} $4 == 0
          StrCpy $R0 "updated"
        ${Else}
          StrCpy $R0 "config_copy_failed"
        ${EndIf}
      ${Else}
        ; user-managed config: do not touch, tell the user what to add
        StrCpy $R0 "unmanaged_skipped"
        DetailPrint "Custom rime_ice.custom.yaml detected (not ime-windows managed); add grammar keys manually, see NOTICE."
      ${EndIf}
    ${EndIf}
  ${Else}
    CreateDirectory "$APPDATA\Rime"
    nsExec::ExecToStack 'cmd /c copy /Y "$PLUGINSDIR\grammar\rime_ice.custom.yaml" "$APPDATA\Rime\rime_ice.custom.yaml" >nul'
    Pop $4
    Pop $5
    ${If} $4 == 0
      StrCpy $R0 "installed"
    ${Else}
      StrCpy $R0 "config_copy_failed"
    ${EndIf}
  ${EndIf}
  DetailPrint "Grammar config: $R0"

  ; ---- redeploy via the installed WeaselDeployer ----
  ReadRegStr $R6 HKLM "Software\Rime\Weasel" "InstallDir"
  ${If} $R6 == ""
    StrCpy $R6 "$PROGRAMFILES64\Rime"
  ${EndIf}
  DetailPrint "Deploying Rime schemas with grammar model..."
  ExecWait '"$R6\WeaselDeployer.exe" /deploy' $1
  DetailPrint "WeaselDeployer exit code: $1"

  ; machine-readable log
  FileOpen $R4 "$APPDATA\Rime\grammar-install-log.txt" w
  FileWrite $R4 "product_version=${PRODUCT_VERSION}-grammar$\r$\n"
  FileWrite $R4 "gram_size=$R7$\r$\n"
  FileWrite $R4 "config=$R0$\r$\n"
  FileWrite $R4 "deployer_dir=$R6$\r$\n"
  FileWrite $R4 "deploy_exit=$1$\r$\n"
  FileClose $R4

  ; uninstall entry (per-user)
  WriteRegStr HKCU "${REG_UNINST_KEY}" "DisplayName" "ime-windows Grammar Model (wanxiang LTS)"
  WriteRegStr HKCU "${REG_UNINST_KEY}" "DisplayVersion" "${PRODUCT_VERSION}"
  WriteRegStr HKCU "${REG_UNINST_KEY}" "Publisher" "ime-windows (Rime/Weasel)"
  WriteRegStr HKCU "${REG_UNINST_KEY}" "UninstallString" '"$APPDATA\Rime\uninstall-grammar.exe"'
  WriteRegDWORD HKCU "${REG_UNINST_KEY}" "NoModify" 1
  WriteRegDWORD HKCU "${REG_UNINST_KEY}" "NoRepair" 1
  WriteUninstaller "$APPDATA\Rime\uninstall-grammar.exe"
SectionEnd

Section "Uninstall"
  ; restore pre-grammar config if we kept a backup
  ${If} ${FileExists} "$APPDATA\Rime\rime_ice.custom.yaml.pre-grammar"
    nsExec::ExecToStack 'cmd /c copy /Y "$APPDATA\Rime\rime_ice.custom.yaml.pre-grammar" "$APPDATA\Rime\rime_ice.custom.yaml" >nul'
    Pop $0
    Pop $1
    Delete "$APPDATA\Rime\rime_ice.custom.yaml.pre-grammar"
  ${EndIf}
  Delete "$APPDATA\Rime\wanxiang-lts-zh-hans.gram"
  Delete "$APPDATA\Rime\grammar-install-log.txt"
  ReadRegStr $R6 HKLM "Software\Rime\Weasel" "InstallDir"
  ${If} $R6 != ""
    ExecWait '"$R6\WeaselDeployer.exe" /deploy' $1
  ${EndIf}
  DeleteRegKey HKCU "${REG_UNINST_KEY}"
SectionEnd
