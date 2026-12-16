@echo off
rem DEMO_v9 paketle (Aether9 Lunar Demo). Eski demo klasorlerine dokunmaz.
cd /d "%~dp0..\.."
echo BASLADI> Saved\A9_v9_Paket.txt
if exist "Aether9_Windows_Demo_v9" (
  echo KLASOR_ZATEN_VAR>> Saved\A9_v9_Paket.txt
  exit /b 1
)
call "%~dp0..\..\Paketle_Demo_v9.bat"
cd /d "%~dp0..\.."
echo BITTI>> Saved\A9_v9_Paket.txt
