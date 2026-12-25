@echo off
rem Paket_foto.bat <surum> <senaryo...>: paketli oyunda senaryo kosar, kareleri Saved\ge_p_<ad>.tar'a koyar. Izleyici DEGILDIR.
cd /d "%~dp0"
set "V=%1"
set "G=%~dp0Aether9_Windows_Demo_v%V%\Windows"
:son
shift
if "%1"=="" goto :eof
rd /S /Q "%G%\Aether9\Saved\Screenshots" 2>NUL
copy /Y Saved\A9S_%1.txt "%G%\Aether9\Saved\a9_sira.txt" >NUL
start "" /wait "%G%\Aether9.exe" /Game/_Project/Maps/A9_Demo_Kokpit -A9Menu=0 -A9Prolog=0 -A9TestKayit -windowed -ResX=1600 -ResY=900 -ExecCmds="a9.Sira a9_sira.txt"
tar -cf Saved\ge_p_%1.tar -C "%G%\Aether9\Saved" Screenshots
copy /Y "%G%\Aether9\Saved\Logs\Aether9.log" Saved\Logs\A9_ge_p_%1.log >NUL
echo PAKETFOTO %1 %TIME%>> Saved\A9_Gece.txt
goto son
