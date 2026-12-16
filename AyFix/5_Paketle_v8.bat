@echo off
rem DEMO_v8 1/3: dali dogrular (fix/aether9-moon-stable = PadSync + AyFix) ve Paketle_Demo_v8.bat calistirir. Eski demo klasorlerine dokunmaz.
cd /d "%~dp0.."
echo BASLADI> Saved\A9_v8_Paket.txt
git branch --show-current > Saved\A9_v8_Dal.txt 2>&1
findstr /b /c:"fix/aether9-moon-stable" Saved\A9_v8_Dal.txt >NUL
if errorlevel 1 (
  echo DAL_YANLIS>> Saved\A9_v8_Paket.txt
  exit /b 1
)
if exist "Aether9_Windows_Demo_v8" (
  echo KLASOR_ZATEN_VAR>> Saved\A9_v8_Paket.txt
  exit /b 1
)
call "%~dp0..\Paketle_Demo_v8.bat"
cd /d "%~dp0.."
echo BITTI>> Saved\A9_v8_Paket.txt
