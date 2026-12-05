@echo off
rem Aether9 - performans taramasi: 1080p, VSync kapali, ic cozunurluk %100 / %80 / %67. Sonuc: OlcumTarama.txt
set "UE=C:\Program Files\Epic Games\UE_5.8"
set "P=%~dp0"
set "G=%P%Aether9_Windows_Test\Windows"
taskkill /IM UnrealEditor.exe /F >NUL 2>&1
taskkill /IM ShaderCompileWorker.exe /F >NUL 2>&1
timeout /t 45 /nobreak >NUL
echo A9 PERFORMANS TARAMASI (1920x1080, VSync kapali)> "%P%OlcumTarama.txt"
for %%S in (100 80 67) do (
  del /Q "%G%\Aether9\Saved\A9Bench.txt" >NUL 2>&1
  start "" /wait "%G%\Aether9.exe" -fullscreen -enablehighdpi -ResX=1920 -ResY=1080 -ExecCmds="r.SetRes 1920x1080f,r.VSync 0,t.MaxFPS 0,r.ScreenPercentage %%S,a9.Bench 25 quit"
  echo ---- r.ScreenPercentage %%S ---->> "%P%OlcumTarama.txt"
  type "%G%\Aether9\Saved\A9Bench.txt">> "%P%OlcumTarama.txt"
  timeout /t 10 /nobreak >NUL
)
echo BITTI>> "%P%OlcumTarama.txt"
start "" "%UE%\Engine\Binaries\Win64\UnrealEditor.exe" "%P%Aether9.uproject"
