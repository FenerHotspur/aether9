@echo off
rem Aether9 GECE IS ZINCIRI - v12: paketle, olc, paketli EXE icinde testleri kostur. Izleyici / kuyruk DEGILDIR.
cd /d "%~dp0"
set "D=Saved\A9_Gece.txt"
set "PG=%~dp0Aether9_Windows_Demo_v12\Windows"
set "MENU=0"
set "M=/Game/_Project/Maps/A9_Demo_Kokpit"
echo BASLADI v12 %TIME%> %D%
if exist "%PG%\Aether9.exe" (echo V11 ZATEN VAR, durdu>> %D% & exit /b 1)
call Paketle_Demo_v12.bat
cd /d "%~dp0"
if not exist "%PG%\Aether9.exe" (echo PAKET HATASI %TIME%>> %D% & exit /b 1)
echo PAKETLENDI %TIME%>> %D%
call Olcum_v12.bat
cd /d "%~dp0"
echo OLCULDU %TIME%>> %D%
call :kos oztest
copy /Y "%PG%\Aether9\Saved\A9_OzTest.txt" "Saved\A9_OzTest_v12_paket.txt" >NUL
call :kos pfoto
set "MENU=1"
call :kos ayar
set "MENU=0"
call :kos tam
call :kos kaza
call :kos yakit
call :kos sert
echo BITTI %TIME%>> %D%
goto :eof
:kos
copy /Y "Saved\A9S_%1.txt" "%PG%\Aether9\Saved\a9_sira.txt" >NUL
start "" /wait "%PG%\Aether9.exe" %M% -A9Menu=%MENU% -windowed -ResX=1280 -ResY=720 -unattended -ExecCmds="a9.Sira a9_sira.txt"
copy /Y "%PG%\Aether9\Saved\Logs\Aether9.log" "Saved\Logs\A9_v12_%1.log" >NUL
echo PAKETLI KOSU %1 bitti (kod %ERRORLEVEL%) %TIME%>> %D%
goto :eof
