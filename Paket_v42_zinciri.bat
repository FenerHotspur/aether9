@echo off
rem v42 paketi ve olcumu. Izleyici DEGILDIR.
cd /d "%~dp0"
set "D=Saved\A9_Gece.txt"
echo BASLADI paket %TIME%> %D%
powershell -NoProfile -Command "Get-PSDrive C,D | ForEach-Object { '{0} bos {1:N1} GB' -f $_.Name, ($_.Free/1GB) }" >> %D%
if exist Saved\er_p.001 (copy /b Saved\er_p.0* Saved\er_paket1.zip >NUL & del Saved\er_p.0*)
if exist Saved\er_paket1.zip (tar -xf Saved\er_paket1.zip & del Saved\er_paket1.zip)
if exist Aether9_Windows_Demo_v42\Windows\Aether9.exe (echo ZATEN VAR>> %D% & goto :eof)
call Paketle_Demo_v42.bat
cd /d "%~dp0"
if not exist Aether9_Windows_Demo_v42\Windows\Aether9.exe (echo PAKET HATASI %TIME%>> %D% & goto :eof)
echo PAKETLENDI %TIME%>> %D%
call Olcum_v42.bat
cd /d "%~dp0"
echo OLCULDU %TIME%>> %D%
cd /d "%~dp0"
set "G=%~dp0Aether9_Windows_Demo_v42\Windows"
copy /Y Saved\A9S_oztest.txt "%G%\Aether9\Saved\a9_sira.txt" >NUL
start "" /wait "%G%\Aether9.exe" /Game/_Project/Maps/A9_Demo_Kokpit -A9Menu=0 -A9Prolog=0 -A9TestKayit -windowed -ResX=1280 -ResY=720 -ExecCmds="a9.Sira a9_sira.txt"
copy /Y "%G%\Aether9\Saved\A9_OzTest.txt" Saved\A9_OzTest_v42_paket.txt >NUL
copy /Y "%G%\Aether9\Saved\A9_Nobet.txt" Saved\A9_Nobet_v42_oztest.txt >NUL
for %%s in (altyazi oda mahalle sokak dosya pompa ay soyuz1 mars) do call :foto %%s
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
copy /Y "%G%\Aether9\Saved\A9_Nobet.txt" Saved\A9_Nobet_v42_%1.txt >NUL
echo FOTO %1 %TIME%>> %D%
goto :eof
