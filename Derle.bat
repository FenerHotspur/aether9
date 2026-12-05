@echo off
rem Aether9 - C++ modulunu derler ve ciktiyi BuildLog.txt dosyasina yazar.
set "UE=C:\Program Files\Epic Games\UE_5.8"
echo Acik Unreal Editor kapatiliyor (Live Coding derlemeyi engeller)...
taskkill /IM UnrealEditor.exe /F >NUL 2>&1
timeout /t 3 /nobreak >nul
echo Derleniyor... Bu pencere kendiliginden kapanir (ilk derleme uzun surer).
call "%UE%\Engine\Build\BatchFiles\Build.bat" Aether9Editor Win64 Development -Project="%~dp0Aether9.uproject" -WaitMutex > "%~dp0BuildLog.txt" 2>&1
echo BITTI>> "%~dp0BuildLog.txt"
