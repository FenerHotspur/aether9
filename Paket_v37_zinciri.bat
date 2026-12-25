@echo off
rem v37 paketi ve olcumu. Izleyici DEGILDIR.
cd /d "%~dp0"
set "D=Saved\A9_Gece.txt"
echo BASLADI paket %TIME%> %D%
powershell -NoProfile -Command "Get-PSDrive C,D | ForEach-Object { '{0} bos {1:N1} GB' -f $_.Name, ($_.Free/1GB) }" >> %D%
if exist Saved\er_p.001 (copy /b Saved\er_p.0* Saved\er_paket1.zip >NUL & del Saved\er_p.0*)
if exist Saved\er_paket1.zip (tar -xf Saved\er_paket1.zip & del Saved\er_paket1.zip)
if exist Aether9_Windows_Demo_v37\Windows\Aether9.exe (echo ZATEN VAR>> %D% & goto :eof)
"C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "%~dp0Aether9.uproject" -ExecutePythonScript="%~dp0Tools\a9_toz_kur.py" -unattended -nosplash -nullrhi -dpcvars=r.GenerateMeshDistanceFields=0 -abslog="%~dp0Saved\Logs\A9_a9_toz_kur.log" >NUL 2>&1
echo toz KURULDU %TIME%>> %D%
"C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "%~dp0Aether9.uproject" -ExecutePythonScript="%~dp0Tools\a9_kp_kur.py" -unattended -nosplash -nullrhi -dpcvars=r.GenerateMeshDistanceFields=0 -abslog="%~dp0Saved\Logs\A9_a9_kp_kur.log" >NUL 2>&1
echo kp KURULDU %TIME%>> %D%
call Paketle_Demo_v37.bat
cd /d "%~dp0"
if not exist Aether9_Windows_Demo_v37\Windows\Aether9.exe (echo PAKET HATASI %TIME%>> %D% & goto :eof)
echo PAKETLENDI %TIME%>> %D%
call Olcum_v37.bat
cd /d "%~dp0"
echo OLCULDU %TIME%>> %D%
cd /d "%~dp0"
set "G=%~dp0Aether9_Windows_Demo_v37\Windows"
copy /Y Saved\A9S_oztest.txt "%G%\Aether9\Saved\a9_sira.txt" >NUL
start "" /wait "%G%\Aether9.exe" /Game/_Project/Maps/A9_Demo_Kokpit -A9Menu=0 -A9Prolog=0 -A9TestKayit -windowed -ResX=1280 -ResY=720 -ExecCmds="a9.Sira a9_sira.txt"
copy /Y "%G%\Aether9\Saved\A9_OzTest.txt" Saved\A9_OzTest_v37_paket.txt >NUL
for %%s in (kayag onden tulum golge seyir) do call :foto %%s
powershell -NoProfile -Command "Get-PSDrive C,D | ForEach-Object { '{0} bos {1:N1} GB' -f $_.Name, ($_.Free/1GB) }" >> %D%
echo BITTI %TIME%>> %D%
goto :eof
:foto
rem paketli oyunda ekran goruntusu
rd /S /Q "%G%\Aether9\Saved\Screenshots" 2>NUL
copy /Y Saved\A9S_%1.txt "%G%\Aether9\Saved\a9_sira.txt" >NUL
start "" /wait "%G%\Aether9.exe" /Game/_Project/Maps/A9_Demo_Kokpit -A9Menu=0 -A9Prolog=0 -A9TestKayit -windowed -ResX=1600 -ResY=900 -ExecCmds="a9.Sira a9_sira.txt"
tar -cf Saved\ge_p_%1.tar -C "%G%\Aether9\Saved" Screenshots
copy /Y "%G%\Aether9\Saved\Logs\Aether9.log" Saved\Logs\A9_ge_p_%1.log >NUL
echo FOTO %1 %TIME%>> %D%
goto :eof
