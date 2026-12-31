@echo off
setlocal
set "VCTOOLS=E:\VS2022BuildTools\VC\Tools\MSVC\14.44.35207"
set "SDKROOT=C:\Program Files (x86)\Windows Kits\10"
set "SDKVER=10.0.19041.0"
set "W=E:\WorkBuddyData\2026-12-31-10-48-41\ime-m0\upstream\weasel"
set "M2=E:\WorkBuddyData\2026-12-31-10-48-41\ime-m2"
set "PATH=%VCTOOLS%\bin\Hostx64\x64;%SDKROOT%\bin\%SDKVER%\x64;%PATH%"
set "INCLUDE=%VCTOOLS%\include;%SDKROOT%\Include\%SDKVER%\ucrt;%SDKROOT%\Include\%SDKVER%\shared;%SDKROOT%\Include\%SDKVER%\um;%SDKROOT%\Include\%SDKVER%\winrt;%SDKROOT%\Include\%SDKVER%\cppwinrt;%W%\include"
set "LIB=%VCTOOLS%\lib\x64;%SDKROOT%\Lib\%SDKVER%\ucrt\x64;%SDKROOT%\Lib\%SDKVER%\um\x64"
cd /d "%M2%\tools"
cl /nologo /EHsc /O2 /std:c++17 /utf-8 rime_dump.cpp /I"%W%\include" /Fe:rime_dump.exe /link "%W%\lib64\rime.lib"
if errorlevel 1 exit /b 1
copy /Y "%W%\output\rime.dll" "%M2%\tools\rime.dll" >nul
if not exist "%M2%\tools\rime.dll" exit /b 1
echo BUILD_OK
