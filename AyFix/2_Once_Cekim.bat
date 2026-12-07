@echo off
rem AYFIX 2/4: degisiklikten ONCE ayni yaklasmayi kaydeder (editor + PIE, Tools/a9_ay_test.py once). Hicbir dosya degismez.
cd /d "%~dp0.."
del Saved\A9_Ay_Test_once.json >NUL 2>&1
echo a9_ay_test.py once> Saved\a9_siradaki.txt
call "%~dp0..\Adim2z_Editor_Ac.bat"
