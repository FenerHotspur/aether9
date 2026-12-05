@echo off
rem Aether9 - paketlenmis Windows surumu (Win64 Development). Cikti: PaketLog.txt, klasor: Aether9_Windows_Test
set "UE=C:\Program Files\Epic Games\UE_5.8"
set "P=%~dp0"
taskkill /IM UnrealEditor.exe /F >NUL 2>&1
taskkill /IM CrashReportClientEditor.exe /F >NUL 2>&1
timeout /t 3 /nobreak >NUL
call "%UE%\Engine\Build\BatchFiles\Build.bat" Aether9Editor Win64 Development -Project="%P%Aether9.uproject" -WaitMutex > "%P%BuildLog.txt" 2>&1
call "%UE%\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun -project="%P%Aether9.uproject" -noP4 -platform=Win64 -clientconfig=Development -build -cook -allmaps -stage -pak -compressed -prereqs -archive -archivedirectory="%P%Aether9_Windows_Test" -utf8output -unattended > "%P%PaketLog.txt" 2>&1
if errorlevel 1 (
  echo PAKET HATASI>> "%P%PaketLog.txt"
) else (
  copy /Y "%P%KONTROLLER.txt" "%P%Aether9_Windows_Test\Windows\KONTROLLER.txt" >NUL
  echo PAKETLENDI>> "%P%PaketLog.txt"
)
start "" "%UE%\Engine\Binaries\Win64\UnrealEditor.exe" "%P%Aether9.uproject"
