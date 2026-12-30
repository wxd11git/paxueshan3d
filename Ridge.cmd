@echo off
setlocal
cd /d "%~dp0"
set "UE-LocalDataCachePath=%~dp0Cache"
set "TEMP=%~dp0Temp"
set "TMP=%TEMP%"
if not exist "%TEMP%" mkdir "%TEMP%"
start "" "D:\Administrator\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe" "%~dp0Alpine.uproject" /Game/Alpine/SilverRidge -game -windowed -ResX=1440 -ResY=810 -nosplash -NoP4

