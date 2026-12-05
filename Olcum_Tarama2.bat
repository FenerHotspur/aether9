@echo off
rem Aether9 - teshis taramasi: 1080p %%80, VSync kapali; hikaye kapali (yerde) / acik (ucusta). Sonuc: OlcumTarama2.txt
set "UE=C:\Program Files\Epic Games\UE_5.8"
set "P=%~dp0"
set "G=%P%Aether9_Windows_Test\Windows"
taskkill /IM UnrealEditor.exe /F >NUL 2>&1
taskkill /IM ShaderCompileWorker.exe /F >NUL 2>&1
timeout /t 90 /nobreak >NUL
echo A9 TESHIS TARAMASI (1920x1080, %%80, VSync kapali)> "%P%OlcumTarama2.txt"
for %%H in (0 1) do (
  del /Q "%G%\Aether9\Saved\A9Bench.txt" >NUL 2>&1
  start "" /wait "%G%\Aether9.exe" -fullscreen -enablehighdpi -ResX=1920 -ResY=1080 -A9Hikaye=%%H -ExecCmds="r.SetRes 1920x1080f,r.VSync 0,t.MaxFPS 0,a9.Bench 25 quit"
  echo ---- hikaye %%H ---->> "%P%OlcumTarama2.txt"
  type "%G%\Aether9\Saved\A9Bench.txt">> "%P%OlcumTarama2.txt"
  copy /Y "%G%\Aether9\Saved\Logs\Aether9.log" "%P%OlcumTarama2_Log_%%H.txt" >NUL
  timeout /t 10 /nobreak >NUL
)
echo BITTI>> "%P%OlcumTarama2.txt"
start "" "%UE%\Engine\Binaries\Win64\UnrealEditor.exe" "%P%Aether9.uproject"
