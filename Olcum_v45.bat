@echo off
rem Demo_v45 paketli deneme: yeni harita ve eski sehir. Izleyici DEGILDIR. Ay ve Mars sinanmaz.
set "P=%~dp0"
set "G=%P%Aether9_Windows_Demo_v45\Windows"
set "S=%G%\Aether9\Saved"
set "D=%P%Saved\A9_Gece.txt"
if not exist "%G%\Aether9.exe" (echo PAKET YOK>> "%D%" & goto :eof)
mkdir "%S%" 2>NUL
set "Y=/Game/Florida/Maps/L_A9_Florida"
set "E=/Game/Florida/EskiSehir/Harita/L_A9_FL_EskiSehir"
call :kos flp "%Y%"
call :kos es5 "%E%"
call :kos mp4 "%E%"
call :kos ck1 "%E%"
call :kos ku1 "%E%"
echo OLCUM v45 bitti %TIME%>> "%D%"
goto :eof
:kos
if not exist "%P%Saved\A9S_%1.txt" (echo SENARYO YOK %1>> "%D%" & goto :eof)
if exist "%S%\Screenshots" rd /S /Q "%S%\Screenshots"
del /Q "%S%\A9Bench.txt" >NUL 2>&1
copy /Y "%P%Saved\A9S_%1.txt" "%S%\a9_sira.txt" >NUL
start "" /wait "%G%\Aether9.exe" %~2 -A9Menu=0 -A9Prolog=0 -A9TestKayit -fullscreen -enablehighdpi -ResX=1920 -ResY=1080 -unattended -ini:Engine:[Audio]:UnfocusedVolumeMultiplier=1.0 -ExecCmds="r.SetRes 1920x1080f,a9.Sira a9_sira.txt"
if exist "%P%Saved\ge_p%1" rd /S /Q "%P%Saved\ge_p%1"
mkdir "%P%Saved\ge_p%1"
if exist "%S%\Screenshots" xcopy /E /Y /Q "%S%\Screenshots" "%P%Saved\ge_p%1\" >NUL
if exist "%S%\Ses" move /Y "%S%\Ses\*.wav" "%P%Saved\ge_p%1\" >NUL
if exist "%S%\A9Bench.txt" copy /Y "%S%\A9Bench.txt" "%P%Saved\ge_p%1\" >NUL
copy /Y "%S%\Logs\Aether9.log" "%P%Saved\Logs\A9_ge_p%1.log" >NUL
tar -cf "%P%Saved\ge_p%1.tar" -C "%P%Saved" ge_p%1
findstr /c:"=== Critical error" /c:"Handled ensure" /c:"EKSIK" "%P%Saved\Logs\A9_ge_p%1.log" >NUL && echo UYARI VAR p%1>> "%D%"
echo KOSU p%1 bitti %TIME%>> "%D%"
goto :eof
