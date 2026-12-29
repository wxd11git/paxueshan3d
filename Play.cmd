@echo off
setlocal
cd /d "%~dp0"
set "UE_HOME=%UE_59_ROOT%"
if not defined UE_HOME for /f "tokens=2,*" %%A in ('reg query "HKLM\SOFTWARE\EpicGames\Unreal Engine\5.9" /v InstalledDirectory 2^>nul') do set "UE_HOME=%%B"
if not defined UE_HOME if exist "%~d0\%USERNAME%\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe" set "UE_HOME=%~d0\%USERNAME%\UE_5.9"
if not defined UE_HOME set "UE_HOME=%ProgramFiles%\Epic Games\UE_5.9"
set "EDITOR=%UE_HOME%\Engine\Binaries\Win64\UnrealEditor.exe"
if not exist "%EDITOR%" (
    echo Cannot find Unreal Engine 5.9. Set UE_59_ROOT to its install directory.
    pause
    exit /b 1
)
set "UE-LocalDataCachePath=%~dp0Cache"
set "UE-ZenDataPath=%~dp0Cache\Zen"
set "TEMP=%~dp0Temp"
set "TMP=%TEMP%"
if not exist "%TEMP%" mkdir "%TEMP%"
if /I "%~1"=="edit" (
    start "" "%EDITOR%" "%~dp0Alpine.uproject" -nosplash -NoP4
) else (
    start "" "%EDITOR%" "%~dp0Alpine.uproject" -game -windowed -ResX=1440 -ResY=810 -nosplash -NoP4
)
