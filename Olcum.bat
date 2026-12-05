@echo off
rem Aether9 - paketlenmis oyunda FPS/VRAM olcumu (editor kapali, 1920x1080 tam ekran). Sonuc: OlcumSonuc.txt
set "UE=C:\Program Files\Epic Games\UE_5.8"
set "P=%~dp0"
set "G=%P%Aether9_Windows_Test\Windows"
taskkill /IM UnrealEditor.exe /F >NUL 2>&1
timeout /t 5 /nobreak >NUL
del /Q "%G%\Aether9\Saved\A9Bench.txt" >NUL 2>&1
start "" /wait "%G%\Aether9.exe" -fullscreen -enablehighdpi -ResX=1920 -ResY=1080 -ExecCmds="r.SetRes 1920x1080f,a9.Bench 30 quit"
copy /Y "%G%\Aether9\Saved\A9Bench.txt" "%P%OlcumSonuc.txt" >NUL
copy /Y "%G%\Aether9\Saved\Logs\Aether9.log" "%P%OlcumOyunLog.txt" >NUL
echo BITTI>> "%P%OlcumSonuc.txt"
start "" "%UE%\Engine\Binaries\Win64\UnrealEditor.exe" "%P%Aether9.uproject"
