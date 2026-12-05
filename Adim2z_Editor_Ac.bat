@echo off
rem Editoru temiz acar ve Saved\a9_siradaki.txt icindeki betikleri calistirir (editor acik kalir).
taskkill /IM Aether9.exe /F >NUL 2>&1
taskkill /IM UnrealEditor.exe /F >NUL 2>&1
taskkill /IM CrashReportClientEditor.exe /F >NUL 2>&1
timeout /t 3 /nobreak >NUL
start "" "C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe" "%~dp0Aether9.uproject" -ExecCmds="py C:/Users/Fener/Documents/Projelerim/Oyunlarim/Aether9/Tools/a9_siradaki.py"
