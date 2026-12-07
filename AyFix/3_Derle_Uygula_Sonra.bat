@echo off
rem AYFIX 3/4: dali dogrular, C++ derler, editoru acar: malzemeyi gunceller (a9_ay_detay_sabit.py) ve ayni yaklasmayi SONRA olarak kaydeder. Paket YOK.
cd /d "%~dp0.."
del Saved\A9_Ay_Test_sonra.json >NUL 2>&1
del Saved\A9_Ay_Detay_Sabit.json >NUL 2>&1
echo BASLADI> Saved\A9_AyFix_3.txt
git branch --show-current > Saved\A9_AyFix_Dal.txt 2>&1
findstr /b /c:"fix/aether9-moon-stable" Saved\A9_AyFix_Dal.txt >NUL
if errorlevel 1 (
  echo DAL_YANLIS>> Saved\A9_AyFix_3.txt
  exit /b 1
)
if not exist "Kaynak_Varliklar\Yedek\2026-12-07_ay\M_A9_Ay_Yorunge.uasset.orig" (
  echo YEDEK_YOK>> Saved\A9_AyFix_3.txt
  exit /b 1
)
call "%~dp0..\Derle.bat"
cd /d "%~dp0.."
findstr /c:"Result: Succeeded" BuildLog.txt >NUL
if errorlevel 1 (
  echo DERLEME_HATASI>> Saved\A9_AyFix_3.txt
  exit /b 1
)
echo DERLENDI>> Saved\A9_AyFix_3.txt
echo a9_ay_detay_sabit.py> Saved\a9_siradaki.txt
echo a9_ay_test.py sonra>> Saved\a9_siradaki.txt
call "%~dp0..\Adim2z_Editor_Ac.bat"
cd /d "%~dp0.."
echo EDITOR_ACILDI>> Saved\A9_AyFix_3.txt
