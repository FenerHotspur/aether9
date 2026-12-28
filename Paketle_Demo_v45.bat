@echo off
rem Aether9 FLORIDA + LUNAR DEMO (acilis A9_Demo_Kokpit) - paketlenmis Windows surumu. Aether9_Windows_Test, Demo_v3, Demo_v4, Demo_v5, Demo_v6, Demo_v7, Demo_v8, Demo_v9, Demo_v10, Demo_v15, Demo_v16, Demo_v42 v43 v44 ve onceki surum klasorlerine DOKUNMAZ.
rem Cikti klasoru: Aether9_Windows_Demo_v45  |  Gunluk: PaketLog_Demo_v45.txt
set "UE=C:\Program Files\Epic Games\UE_5.8"
set "P=%~dp0"
rem Demolar D diskinde durur (sahibin karari, 25 Aralik 2026); proje klasorunde yalniz baglanti kalir.
if not exist "D:\Oyunlarim\Aether9_Demolar\Aether9_Windows_Demo_v45" mkdir "D:\Oyunlarim\Aether9_Demolar\Aether9_Windows_Demo_v45"
if not exist "%P%Aether9_Windows_Demo_v45" mklink /J "%P%Aether9_Windows_Demo_v45" "D:\Oyunlarim\Aether9_Demolar\Aether9_Windows_Demo_v45"
rem Yalniz bu projenin editoru kapanir; baska Unreal projelerine dokunulmaz.
powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"name='UnrealEditor.exe'\" | Where-Object { $_.CommandLine -like '*Aether9.uproject*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"
timeout /t 3 /nobreak >NUL
call "%UE%\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun -project="%P%Aether9.uproject" -noP4 -platform=Win64 -clientconfig=Development -build -cook -map=/Game/Florida/UcKm/Harita/L_A9_Florida_3km+/Game/Florida/Maps/L_A9_Florida+/Game/Florida/EskiSehir/Harita/L_A9_FL_EskiSehir+/Game/Florida/MeseYolu/Harita/L_A9_FL_MeseYolu+/Game/_Project/Maps/A9_Demo_Kokpit+/Game/_Project/Maps/L_Test -stage -pak -compressed -prereqs -archive -archivedirectory="%P%Aether9_Windows_Demo_v45" -utf8output -unattended > "%P%PaketLog_Demo_v45.txt" 2>&1
if errorlevel 1 (
  echo PAKET HATASI>> "%P%PaketLog_Demo_v45.txt"
) else (
  copy /Y "%P%KONTROLLER.txt" "%P%Aether9_Windows_Demo_v45\Windows\KONTROLLER.txt" >NUL
  if exist "%P%Kisisel_Radyo\istasyonlar.txt" (mkdir "%P%Aether9_Windows_Demo_v45\Windows\Radyo" 2>NUL & copy /Y "%P%Kisisel_Radyo\istasyonlar.txt" "%P%Aether9_Windows_Demo_v45\Windows\Radyo\istasyonlar.txt" >NUL)
  xcopy /E /I /Y /Q "%P%Lisanslar" "%P%Aether9_Windows_Demo_v45\Windows\Lisanslar" >NUL
  copy /Y "%P%Tools\Aether9_Yeni_Kokpit_Demo.bat" "%P%Aether9_Windows_Demo_v45\Windows\Aether9_Yeni_Kokpit_Demo.bat" >NUL
  echo PAKETLENDI>> "%P%PaketLog_Demo_v45.txt"
)
