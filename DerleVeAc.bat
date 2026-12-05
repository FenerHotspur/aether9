@echo off
rem Aether9 - editoru kapatir, C++ derler, basariliysa editoru yeniden acar. Cikti: BuildLog.txt
set "UE=C:\Program Files\Epic Games\UE_5.8"
taskkill /IM UnrealEditor.exe /F >NUL 2>&1
taskkill /IM CrashReportClientEditor.exe /F >NUL 2>&1
timeout /t 3 /nobreak >NUL
call "%UE%\Engine\Build\BatchFiles\Build.bat" Aether9Editor Win64 Development -Project="%~dp0Aether9.uproject" -WaitMutex > "%~dp0BuildLog.txt" 2>&1
if errorlevel 1 (
  echo DERLEME HATASI>> "%~dp0BuildLog.txt"
  exit /b 1
)
echo BITTI>> "%~dp0BuildLog.txt"
start "" "%UE%\Engine\Binaries\Win64\UnrealEditor.exe" "%~dp0Aether9.uproject"
