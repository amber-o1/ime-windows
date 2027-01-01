; ime-windows M5 all-in-one installer (= M3 runtime + M4 quick fixes + wanxiang grammar model; GPL-3.0 project, model CC-BY-4.0)
; Build: makensis /DWEASEL_VERSION=0.18.0 /DWEASEL_BUILD=0 /DPRODUCT_VERSION=0.18.0.0-m5 install-m5-allinone.nsi
Unicode true

!include "FileFunc.nsh"
!include "LogicLib.nsh"
!include "MUI2.nsh"
!include "x64.nsh"
!include "winVer.nsh"

!ifndef WEASEL_VERSION
  !define WEASEL_VERSION "0.18.0"
!endif
!ifndef WEASEL_BUILD
  !define WEASEL_BUILD "0"
!endif
!ifndef PRODUCT_VERSION
  !define PRODUCT_VERSION "0.18.0.0-m5"
!endif

!define APP_NAME "小狼毫输入法"
!define APP_PUBLISHER "ime-windows (Rime/Weasel)"
!define APP_URL "https://github.com/amber-o1/ime-windows"
!define REG_UNINST_KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\Weasel"
!define REG_WEASEL_KEY "Software\Rime\Weasel"

Name "${APP_NAME} ${WEASEL_VERSION} (M5 All-in-One)"
OutFile "..\dist\ime-windows-${PRODUCT_VERSION}-allinone-setup.exe"
InstallDir "$PROGRAMFILES64\Rime"
InstallDirRegKey HKLM "${REG_WEASEL_KEY}" "InstallDir"
RequestExecutionLevel admin
SetCompressor /SOLID lzma

VIProductVersion "${WEASEL_VERSION}.${WEASEL_BUILD}"
VIAddVersionKey /LANG=2052 "ProductName" "${APP_NAME}"
VIAddVersionKey /LANG=2052 "Comments" "基于 Rime / Weasel 的 Windows 中文输入法发行版（M5 All-in-One，含万象语法模型）"
VIAddVersionKey /LANG=2052 "CompanyName" "${APP_PUBLISHER}"
VIAddVersionKey /LANG=2052 "LegalCopyright" "GPL-3.0; 上游 Copyleft RIME Developers"
VIAddVersionKey /LANG=2052 "FileDescription" "${APP_NAME} 安装程序"
VIAddVersionKey /LANG=2052 "FileVersion" "${PRODUCT_VERSION}"

; ---------------------------------------------------------------- pages
!insertmacro MUI_PAGE_LICENSE "stage\LICENSE.txt"
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH

!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_UNPAGE_FINISH

!insertmacro MUI_LANGUAGE "SimpChinese"
!insertmacro MUI_LANGUAGE "English"

; ---------------------------------------------------------------- init
Function .onInit
  ${IfNot} ${AtLeastWin8.1}
    MessageBox MB_OK "需要 Windows 8.1 或更高版本。"
    Abort
  ${EndIf}

  ; Stop a previously registered WeaselServer so files can be replaced.
  ReadRegStr $R0 HKLM "${REG_WEASEL_KEY}" "WeaselRoot"
  ${If} $R0 != ""
    ExecWait '"$R0\WeaselServer.exe" /quit'
    Sleep 500
  ${EndIf}
FunctionEnd

; ---------------------------------------------------------------- sections
Section "Weasel M3" SecMain
  SectionIn RO

  IfFileExists "$INSTDIR\WeaselServer.exe" 0 +3
    ExecWait '"$INSTDIR\WeaselServer.exe" /quit'
    Sleep 400

  SetOutPath "$INSTDIR"
  File "stage\WeaselServer.exe"
  File "stage\WeaselDeployer.exe"
  File "stage\WeaselSetup.exe"
  File "stage\rime.dll"
  File "stage\WinSparkle.dll"
  File "stage\weasel.dll"
  File "stage\weaselx64.dll"
  File "stage\7z.exe"
  File "stage\7z.dll"
  File "stage\curl.exe"
  File "stage\curl-ca-bundle.crt"
  File "stage\start_service.bat"
  File "stage\stop_service.bat"
  File "stage\WeaselLanguageProfile.ps1"
  File "stage\check_windows_version.js"
  File "stage\LICENSE.txt"
  File "stage\README.txt"
  File "stage\THIRD-PARTY-NOTICES.md"

  SetOutPath "$INSTDIR\Win32"
  File "stage\Win32\WeaselServer.exe"
  File "stage\Win32\WeaselDeployer.exe"
  File "stage\Win32\rime.dll"
  File "stage\Win32\WinSparkle.dll"

  SetOutPath "$INSTDIR\data"
  File "stage\data\weasel.yaml"
  File "stage\data\essay.txt"
  SetOutPath "$INSTDIR\data\opencc"
  File "stage\data\opencc\*.*"

  SetOutPath "$INSTDIR\licenses"
  File "stage\licenses\*.*"

  SetOutPath "$INSTDIR"
  SetOutPath "$INSTDIR\preset\rime-ice"
  File /r "stage\preset\rime-ice\*.*"
  SetOutPath "$INSTDIR\preset\m2-fix"
  File /r "stage\preset\m2-fix\*.*"
  SetOutPath "$INSTDIR\preset\m3-fix"
  File /r "stage\preset\m3-fix\*.*"
  SetOutPath "$INSTDIR\preset\m4-fix"
  File /r "stage\preset\m4-fix\*.*"
  SetOutPath "$INSTDIR\grammar"
  File "stage\grammar\NOTICE-wanxiang.txt"
  SetOutPath "$INSTDIR"

  ; Register the TSF text service (copies weasel.dll/weaselx64.dll to system dirs).
  DetailPrint "Registering Weasel TSF text service..."
  ExecWait '"$INSTDIR\WeaselSetup.exe" /s' $0
  ${If} $0 != 0
    MessageBox MB_ICONSTOP "WeaselSetup.exe /s failed (exit code $0)."
    Abort
  ${EndIf}

  ; Uninstall entry + shortcuts info (32-bit registry view, same as WeaselSetup).
  WriteRegStr HKLM "${REG_WEASEL_KEY}" "InstallDir" "$INSTDIR"
  WriteRegStr HKLM "${REG_UNINST_KEY}" "DisplayName" "${APP_NAME}"
  WriteRegStr HKLM "${REG_UNINST_KEY}" "DisplayIcon" '"$INSTDIR\WeaselServer.exe"'
  WriteRegStr HKLM "${REG_UNINST_KEY}" "DisplayVersion" "${PRODUCT_VERSION}"
  WriteRegStr HKLM "${REG_UNINST_KEY}" "Publisher" "${APP_PUBLISHER}"
  WriteRegStr HKLM "${REG_UNINST_KEY}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKLM "${REG_UNINST_KEY}" "UninstallString" '"$INSTDIR\uninstall.exe"'
  WriteRegDWORD HKLM "${REG_UNINST_KEY}" "NoModify" 1
  WriteRegDWORD HKLM "${REG_UNINST_KEY}" "NoRepair" 1
  WriteUninstaller "$INSTDIR\uninstall.exe"

  ; Autostart for WeaselServer in the native (64-bit) registry view.
  SetRegView 64
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Run" "WeaselServer" '"$INSTDIR\WeaselServer.exe"'
  ; read back immediately (before any host policy could revert the key)
  ReadRegStr $R5 HKLM "Software\Microsoft\Windows\CurrentVersion\Run" "WeaselServer"
  SetRegView 32

  ; First-run user data: copy the bundled rime-ice preset only when the user
  ; does not have a rime_ice configuration yet.
  StrCpy $R6 "kept_existing"
  StrCpy $R7 "0"
  DetailPrint "Checking user data directory..."
  ${If} ${FileExists} "$APPDATA\Rime\rime_ice.schema.yaml"
    DetailPrint "Existing rime-ice configuration found in $APPDATA\Rime, keeping it."
  ${Else}
    CreateDirectory "$APPDATA\Rime"
    DetailPrint "Copying rime-ice preset to $APPDATA\Rime ..."
    nsExec::ExecToStack 'cmd /c xcopy /E /I /Y /Q "$INSTDIR\preset\rime-ice" "$APPDATA\Rime" >nul'
    Pop $7
    Pop $R6
    StrCpy $R6 "copied_preset"
  ${EndIf}

  ; ---- M2 rule fixes: idempotent for both fresh preset and existing user data ----
  DetailPrint "Applying M2 rule fixes..."
  StrCpy $R8 "skipped_existing"
  ${IfNot} ${FileExists} "$APPDATA\Rime\rime_ice.custom.yaml"
    CreateDirectory "$APPDATA\Rime"
    nsExec::ExecToStack 'cmd /c copy /Y "$INSTDIR\preset\m2-fix\rime_ice.custom.yaml" "$APPDATA\Rime\rime_ice.custom.yaml" >nul'
    Pop $2
    Pop $3
    ${If} $2 == 0
      StrCpy $R8 "installed"
    ${Else}
      StrCpy $R8 "copy_failed"
    ${EndIf}
  ${EndIf}
  StrCpy $R9 "no_custom_phrase"
  ${If} ${FileExists} "$APPDATA\Rime\custom_phrase.txt"
    StrCpy $R9 "present"
    nsExec::ExecToStack 'cmd /c findstr /C:"jintiantianqihenha" "$APPDATA\Rime\custom_phrase.txt" >nul'
    Pop $2
    Pop $3
    ${If} $2 != 0
      nsExec::ExecToStack 'cmd /c type "$INSTDIR\preset\m2-fix\custom_phrase_m2.txt" >> "$APPDATA\Rime\custom_phrase.txt"'
      Pop $4
      Pop $5
      ${If} $4 == 0
        StrCpy $R9 "appended"
      ${Else}
        StrCpy $R9 "append_failed"
      ${EndIf}
    ${EndIf}
  ${EndIf}
  DetailPrint "M2 rule fixes: yaml=$R8 custom_phrase=$R9"

  ; ---- M3 rule/generation fixes (idempotent; existing and fresh user dirs) ----
  DetailPrint "Applying M3 rule fixes..."
  StrCpy $R1 "present"
  ${If} ${FileExists} "$APPDATA\Rime\rime_ice.dict.yaml"
    nsExec::ExecToStack 'cmd /c findstr /C:"en_mixed" "$APPDATA\Rime\rime_ice.dict.yaml" >nul'
    Pop $2
    Pop $3
    ${If} $2 != 0
      nsExec::ExecToStack 'cmd /c copy /Y "$INSTDIR\preset\m3-fix\rime_ice.dict.yaml" "$APPDATA\Rime\rime_ice.dict.yaml" >nul'
      Pop $4
      Pop $5
      ${If} $4 == 0
        StrCpy $R1 "installed"
      ${Else}
        StrCpy $R1 "copy_failed"
      ${EndIf}
    ${EndIf}
  ${Else}
    nsExec::ExecToStack 'cmd /c copy /Y "$INSTDIR\preset\m3-fix\rime_ice.dict.yaml" "$APPDATA\Rime\rime_ice.dict.yaml" >nul'
    Pop $4
    Pop $5
    ${If} $4 == 0
      StrCpy $R1 "installed"
    ${Else}
      StrCpy $R1 "copy_failed"
    ${EndIf}
  ${EndIf}
  StrCpy $R2 "present"
  ${IfNot} ${FileExists} "$APPDATA\Rime\en_mixed.dict.yaml"
    nsExec::ExecToStack 'cmd /c copy /Y "$INSTDIR\preset\m3-fix\en_mixed.dict.yaml" "$APPDATA\Rime\en_mixed.dict.yaml" >nul'
    Pop $4
    Pop $5
    ${If} $4 == 0
      StrCpy $R2 "installed"
    ${Else}
      StrCpy $R2 "copy_failed"
    ${EndIf}
  ${EndIf}
  StrCpy $R3 "no_custom_phrase"
  ${If} ${FileExists} "$APPDATA\Rime\custom_phrase.txt"
    StrCpy $R3 "present"
    nsExec::ExecToStack 'cmd /c findstr /C:"zzuhi" "$APPDATA\Rime\custom_phrase.txt" >nul'
    Pop $2
    Pop $3
    ${If} $2 != 0
      nsExec::ExecToStack 'cmd /c type "$INSTDIR\preset\m3-fix\custom_phrase_m3_add.txt" >> "$APPDATA\Rime\custom_phrase.txt"'
      Pop $4
      Pop $5
      ${If} $4 == 0
        StrCpy $R3 "appended"
      ${Else}
        StrCpy $R3 "append_failed"
      ${EndIf}
    ${EndIf}
  ${EndIf}
  DetailPrint "M3 rule fixes: dict=$R1 en_mixed=$R2 custom_phrase=$R3"

  ; ---- M4 quick fixes: idempotent alias append (marker znogguo is substring-unique) ----
  DetailPrint "Applying M4 quick fixes..."
  StrCpy $R0 "no_custom_phrase"
  ${If} ${FileExists} "$APPDATA\Rime\custom_phrase.txt"
    StrCpy $R0 "present"
    nsExec::ExecToStack 'cmd /c findstr /C:"znogguo" "$APPDATA\Rime\custom_phrase.txt" >nul'
    Pop $2
    Pop $3
    ${If} $2 != 0
      nsExec::ExecToStack 'cmd /c type "$INSTDIR\preset\m4-fix\custom_phrase_m4_add.txt" >> "$APPDATA\Rime\custom_phrase.txt"'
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

  DetailPrint "Deploying Rime schemas (first deployment may take a minute)..."
  ExecWait '"$INSTDIR\WeaselDeployer.exe" /deploy' $1
  DetailPrint "WeaselDeployer exit code: $1"

  ; Machine-readable install log (used by the elevated test script).
  FileOpen $R4 "$INSTDIR\install-log.txt" w
  FileWrite $R4 "product_version=${PRODUCT_VERSION}$\r$\n"
  FileWrite $R4 "install_dir=$INSTDIR$\r$\n"
  FileWrite $R4 "weasel_setup_exit=$0$\r$\n"
  FileWrite $R4 "run_value_written=$R5$\r$\n"
  FileWrite $R4 "preset_mode=$R6$\r$\n"
  FileWrite $R4 "preset_xcopy_exit=$7$\r$\n"
  FileWrite $R4 "m2_custom_yaml=$R8$\r$\n"
  FileWrite $R4 "m2_custom_phrase=$R9$\r$\n"
  FileWrite $R4 "m3_dict=$R1$\r$\n"
  FileWrite $R4 "m3_en_mixed=$R2$\r$\n"
  FileWrite $R4 "m3_custom_phrase=$R3$\r$\n"
  FileWrite $R4 "m4_custom_phrase=$R0$\r$\n"
  FileWrite $R4 "deploy_exit=$1$\r$\n"
  ; ---- M5 all-in-one: grammar model (wanxiang LTS, CC-BY-4.0, see NOTICE) ----
  DetailPrint "Installing grammar model (384 MB)..."
  InitPluginsDir
  SetOutPath "$PLUGINSDIR\grammar"
  File "stage\grammar\wanxiang-lts-zh-hans.gram"
  File "stage\grammar\rime_ice.custom.yaml"
  SetOutPath "$APPDATA\Rime"
  CreateDirectory "$APPDATA\Rime"
  CopyFiles /SILENT "$PLUGINSDIR\grammar\wanxiang-lts-zh-hans.gram" "$APPDATA\Rime\wanxiang-lts-zh-hans.gram"
  StrCpy $R1 "no_config"
  ${If} ${FileExists} "$APPDATA\Rime\rime_ice.custom.yaml"
    nsExec::ExecToStack 'cmd /c findstr /C:"grammar/language" "$APPDATA\Rime\rime_ice.custom.yaml" >nul'
    Pop $2
    Pop $3
    ${If} $2 == 0
      StrCpy $R1 "already_grammar"
    ${Else}
      nsExec::ExecToStack 'cmd /c findstr /C:"# ime-windows" "$APPDATA\Rime\rime_ice.custom.yaml" >nul'
      Pop $2
      Pop $3
      ${If} $2 == 0
        nsExec::ExecToStack 'cmd /c copy /Y "$APPDATA\Rime\rime_ice.custom.yaml" "$APPDATA\Rime\rime_ice.custom.yaml.pre-grammar" >nul'
        Pop $4
        Pop $5
        nsExec::ExecToStack 'cmd /c copy /Y "$PLUGINSDIR\grammar\rime_ice.custom.yaml" "$APPDATA\Rime\rime_ice.custom.yaml" >nul'
        Pop $4
        Pop $5
        ${If} $4 == 0
          StrCpy $R1 "updated"
        ${Else}
          StrCpy $R1 "config_copy_failed"
        ${EndIf}
      ${Else}
        StrCpy $R1 "unmanaged_skipped"
        DetailPrint "Custom rime_ice.custom.yaml detected; grammar keys NOT applied (see $INSTDIR\grammar\NOTICE-wanxiang.txt)."
      ${EndIf}
    ${EndIf}
  ${Else}
    nsExec::ExecToStack 'cmd /c copy /Y "$PLUGINSDIR\grammar\rime_ice.custom.yaml" "$APPDATA\Rime\rime_ice.custom.yaml" >nul'
    Pop $4
    Pop $5
    ${If} $4 == 0
      StrCpy $R1 "installed"
    ${Else}
      StrCpy $R1 "config_copy_failed"
    ${EndIf}
  ${EndIf}
  DetailPrint "Grammar model: $R1"

  ; append grammar result to the install log (base fields already flushed)
  FileOpen $R4 "$INSTDIR\install-log.txt" a
  FileSeek $R4 0 END
  FileWrite $R4 "m5_grammar=$R1$\r$\n"
  FileClose $R4

  DetailPrint "Starting WeaselServer..."
  Exec '"$INSTDIR\WeaselServer.exe"'
SectionEnd

Section "Start Menu Shortcuts" SecShortcuts
  SetShellVarContext all
  CreateDirectory "$SMPROGRAMS\小狼毫"
  CreateShortCut "$SMPROGRAMS\小狼毫\重新部署.lnk" "$INSTDIR\WeaselDeployer.exe" "/deploy"
  CreateShortCut "$SMPROGRAMS\小狼毫\输入法设定.lnk" "$INSTDIR\WeaselDeployer.exe"
  CreateShortCut "$SMPROGRAMS\小狼毫\使用说明.lnk" "$INSTDIR\README.txt"
  CreateShortCut "$SMPROGRAMS\小狼毫\卸载小狼毫.lnk" "$INSTDIR\uninstall.exe"
SectionEnd

; ---------------------------------------------------------------- uninstall
Section "Uninstall"
  ExecWait '"$INSTDIR\WeaselServer.exe" /quit'
  Sleep 500

  ; Unregister TSF profile and delete system DLLs.
  ExecWait '"$INSTDIR\WeaselSetup.exe" /u' $0

  DeleteRegKey HKLM "${REG_WEASEL_KEY}"
  DeleteRegKey HKLM "Software\Rime"
  DeleteRegKey HKLM "${REG_UNINST_KEY}"

  SetRegView 64
  DeleteRegValue HKLM "Software\Microsoft\Windows\CurrentVersion\Run" "WeaselServer"
  SetRegView 32

  SetShellVarContext all
  RMDir /r "$SMPROGRAMS\小狼毫"

  SetOutPath "$TEMP"
  RMDir /r "$INSTDIR"
SectionEnd
