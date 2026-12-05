@echo off
rem Aether9 - editoru DirectX 11 ile acar (DX12 siyah ekran testi).
taskkill /IM UnrealEditor.exe /F >NUL 2>&1
taskkill /IM CrashReportClientEditor.exe /F >NUL 2>&1
timeout /t 2 /nobreak >NUL
start "" "C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe" "%~dp0Aether9.uproject" -dx11
