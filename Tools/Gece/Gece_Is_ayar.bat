@echo off
rem Aether9 GECE IS ZINCIRI - ufuk parlakligi + sert inis + tam simulasyon (editor -game). Izleyici / kuyruk DEGILDIR.
cd /d "%~dp0"
set "D=Saved\A9_Gece.txt"
set "EDX=C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64"
set "M=/Game/_Project/Maps/A9_Demo_Kokpit"
echo BASLADI %TIME%> %D%
call Derle.bat
cd /d "%~dp0"
findstr /c:"Result: Succeeded" BuildLog.txt >NUL || (echo DERLEME HATASI %TIME%>> %D% & exit /b 1)
echo DERLENDI %TIME%>> %D%
call :kos deney7
call :kos sert
call :kos tamsim
echo BITTI %TIME%>> %D%
goto :eof
:kos
copy /Y "Saved\A9S_%1.txt" "Saved\a9_sira.txt" >NUL
start "" /wait "%EDX%\UnrealEditor.exe" "%~dp0Aether9.uproject" %M% -game -A9Menu=0 -windowed -ResX=1280 -ResY=720 -unattended -abslog="%~dp0Saved\Logs\A9_Gece_%1.log" -ExecCmds="a9.Sira a9_sira.txt"
echo KOSU %1 bitti (kod %ERRORLEVEL%) %TIME%>> %D%
goto :eof
