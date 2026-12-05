@echo off
rem Aether9 - ayar taramasi (1080p, sg=High kullanici ayari). Sonuc: OlcumTarama3.txt
set "UE=C:\Program Files\Epic Games\UE_5.8"
set "P=%~dp0"
set "G=%P%Aether9_Windows_Test\Windows"
taskkill /IM UnrealEditor.exe /F >NUL 2>&1
taskkill /IM ShaderCompileWorker.exe /F >NUL 2>&1
timeout /t 20 /nobreak >NUL
echo A9 AYAR TARAMASI (1920x1080)> "%P%OlcumTarama3.txt"
call :olc A "r.DistanceFieldShadowing 0,r.DistanceFieldAO 0"
call :olc B "r.DistanceFieldShadowing 0,r.DistanceFieldAO 0,r.ScreenPercentage 70"
call :olc C "r.DistanceFieldShadowing 0,r.DistanceFieldAO 0,sg.ShadowQuality 1,sg.PostProcessQuality 1"
call :olc D "r.DistanceFieldShadowing 0,r.DistanceFieldAO 0,sg.ShadowQuality 1,sg.PostProcessQuality 1,r.ScreenPercentage 70"
echo BITTI>> "%P%OlcumTarama3.txt"
start "" "%UE%\Engine\Binaries\Win64\UnrealEditor.exe" "%P%Aether9.uproject"
exit /b
:olc
del /Q "%G%\Aether9\Saved\A9Bench.txt" >NUL 2>&1
start "" /wait "%G%\Aether9.exe" -fullscreen -enablehighdpi -ResX=1920 -ResY=1080 -ExecCmds="r.SetRes 1920x1080f,%~2,a9.Bench 25 quit"
echo ---- %1: %~2 ---->> "%P%OlcumTarama3.txt"
type "%G%\Aether9\Saved\A9Bench.txt">> "%P%OlcumTarama3.txt"
timeout /t 5 /nobreak >NUL
exit /b
