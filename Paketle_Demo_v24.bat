@echo off
rem Aether9 LUNAR DEMO (acilis A9_Demo_Kokpit) - paketlenmis Windows surumu. Aether9_Windows_Test, Demo_v3, Demo_v4, Demo_v5, Demo_v6, Demo_v7, Demo_v8, Demo_v9, Demo_v10, Demo_v15, Demo_v16, Demo_v17 ve onceki surum klasorlerine DOKUNMAZ.
rem Cikti klasoru: Aether9_Windows_Demo_v24  |  Gunluk: PaketLog_Demo_v24.txt
set "UE=C:\Program Files\Epic Games\UE_5.8"
set "P=%~dp0"
taskkill /IM UnrealEditor.exe /F >NUL 2>&1
taskkill /IM CrashReportClientEditor.exe /F >NUL 2>&1
timeout /t 3 /nobreak >NUL
call "%UE%\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun -project="%P%Aether9.uproject" -noP4 -platform=Win64 -clientconfig=Development -build -cook -map=/Game/_Project/Maps/A9_Demo_Kokpit+/Game/_Project/Maps/L_Test -stage -pak -compressed -prereqs -archive -archivedirectory="%P%Aether9_Windows_Demo_v24" -utf8output -unattended > "%P%PaketLog_Demo_v24.txt" 2>&1
if errorlevel 1 (
  echo PAKET HATASI>> "%P%PaketLog_Demo_v24.txt"
) else (
  copy /Y "%P%KONTROLLER.txt" "%P%Aether9_Windows_Demo_v24\Windows\KONTROLLER.txt" >NUL
  copy /Y "%P%Tools\Aether9_Yeni_Kokpit_Demo.bat" "%P%Aether9_Windows_Demo_v24\Windows\Aether9_Yeni_Kokpit_Demo.bat" >NUL
  echo PAKETLENDI>> "%P%PaketLog_Demo_v24.txt"
)
