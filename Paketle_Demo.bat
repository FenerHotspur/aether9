@echo off
rem Aether9 YENI KOKPIT DEMOSU - paketlenmis Windows surumu. Eski Aether9_Windows_Test klasorune DOKUNMAZ.
rem Cikti klasoru: Aether9_Windows_Demo_v3  |  Gunluk: PaketLog_Demo.txt
set "UE=C:\Program Files\Epic Games\UE_5.8"
set "P=%~dp0"
taskkill /IM UnrealEditor.exe /F >NUL 2>&1
taskkill /IM CrashReportClientEditor.exe /F >NUL 2>&1
timeout /t 3 /nobreak >NUL
call "%UE%\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun -project="%P%Aether9.uproject" -noP4 -platform=Win64 -clientconfig=Development -build -cook -map=/Game/_Project/Maps/A9_Demo_Kokpit+/Game/_Project/Maps/L_Test -stage -pak -compressed -prereqs -archive -archivedirectory="%P%Aether9_Windows_Demo_v3" -utf8output -unattended > "%P%PaketLog_Demo.txt" 2>&1
if errorlevel 1 (
  echo PAKET HATASI>> "%P%PaketLog_Demo.txt"
) else (
  copy /Y "%P%KONTROLLER.txt" "%P%Aether9_Windows_Demo_v3\Windows\KONTROLLER.txt" >NUL
  copy /Y "%P%Tools\Aether9_Yeni_Kokpit_Demo.bat" "%P%Aether9_Windows_Demo_v3\Windows\Aether9_Yeni_Kokpit_Demo.bat" >NUL
  echo PAKETLENDI>> "%P%PaketLog_Demo.txt"
)
start "" "%UE%\Engine\Binaries\Win64\UnrealEditor.exe" "%P%Aether9.uproject"
