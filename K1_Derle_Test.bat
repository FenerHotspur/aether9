@echo off
rem KONTROL BATCH (K1): dali dogrular, C++ derler, editoru acip PIE kontrol testini calistirir. Paket YOK.
cd /d "%~dp0"
if not exist Saved mkdir Saved
del Saved\A9_K1_Test.json >NUL 2>&1
echo BASLADI> Saved\A9_K1_Durum.txt
git branch --show-current > Saved\A9_K1_Dal.txt 2>&1
git status --short >> Saved\A9_K1_Dal.txt 2>&1
findstr /b /c:"feat/aether9-cockpit" Saved\A9_K1_Dal.txt >NUL
if errorlevel 1 (
  echo DAL_YANLIS>> Saved\A9_K1_Durum.txt
  exit /b 1
)
call "%~dp0Derle.bat"
cd /d "%~dp0"
findstr /c:"Result: Succeeded" BuildLog.txt >NUL
if errorlevel 1 (
  echo DERLEME_HATASI>> Saved\A9_K1_Durum.txt
  exit /b 1
)
echo DERLENDI>> Saved\A9_K1_Durum.txt
echo a9_k1_kontrol_test.py> Saved\a9_siradaki.txt
call "%~dp0Adim2z_Editor_Ac.bat"
cd /d "%~dp0"
echo EDITOR_ACILDI>> Saved\A9_K1_Durum.txt
