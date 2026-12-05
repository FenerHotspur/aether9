@echo off
rem Aether9 projesini Unreal Editor ile acar (acik editoru once kapatir).
taskkill /IM UnrealEditor.exe /F >NUL 2>&1
taskkill /IM CrashReportClientEditor.exe /F >NUL 2>&1
timeout /t 2 /nobreak >NUL
start "" "C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe" "%~dp0Aether9.uproject"
