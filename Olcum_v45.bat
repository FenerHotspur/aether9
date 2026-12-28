@echo off
rem Demo_v45 paketli deneme: yeni harita ve eski sehir. Izleyici DEGILDIR. Ay ve Mars sinanmaz.
set "P=%~dp0"
set "G=%P%Aether9_Windows_Demo_v45\Windows"
set "S=%G%\Aether9\Saved"
set "D=%P%Saved\A9_Gece.txt"
if not exist "%G%\Aether9.exe" (echo PAKET YOK>> "%D%" & goto :eof)
mkdir "%S%" 2>NUL
set "Y=/Game/Florida/UcKm/Harita/L_A9_Florida_3km"
set "E=/Game/Florida/EskiSehir/Harita/L_A9_FL_EskiSehir"
rem Iki gecis: ilk gecis PSO onbellegini doldurur, ikinci gecis takilmayi olcer. Sonra ayni sahne DX11 ve DX12 ile.
call :kos uk1 "%Y%"
call :kos uk1 "%Y%" "" _iki
call :kos uk1 "%Y%" -dx11 _dx11
call :kos uk1 "%Y%" -dx12 _dx12
call :kos ye5 "%Y%"
call :kos ln1 "%Y%"
call :kos bk1 "%Y%"
call :kos so1 "%Y%"
call :kos rp1 "%Y%"
call :kos es8 "%E%"
call :kos rd2 "%E%"
call :kos mn1 "%Y%" "" "" 1
echo OLCUM v45 bitti %TIME%>> "%D%"
goto :eof
:kos
set "MN=0"
if "%~5"=="1" set "MN=1"
set "AD=%1%~4"
if not exist "%P%Saved\A9S_%1.txt" (echo SENARYO YOK %1>> "%D%" & goto :eof)
if exist "%S%\Screenshots" rd /S /Q "%S%\Screenshots"
del /Q "%S%\A9Bench.txt" >NUL 2>&1
copy /Y "%P%Saved\A9S_%1.txt" "%S%\a9_sira.txt" >NUL
start "" /wait "%G%\Aether9.exe" %~2 %~3 -A9Menu=%MN% -A9Prolog=0 -A9TestKayit -fullscreen -enablehighdpi -ResX=1920 -ResY=1080 -unattended -ini:Engine:[Audio]:UnfocusedVolumeMultiplier=1.0 -ExecCmds="r.SetRes 1920x1080f,a9.Sira a9_sira.txt"
if exist "%P%Saved\ge_p%AD%" rd /S /Q "%P%Saved\ge_p%AD%"
mkdir "%P%Saved\ge_p%AD%"
if exist "%S%\Screenshots" xcopy /E /Y /Q "%S%\Screenshots" "%P%Saved\ge_p%AD%\" >NUL
if exist "%S%\Ses" move /Y "%S%\Ses\*.wav" "%P%Saved\ge_p%AD%\" >NUL
if exist "%S%\A9Bench.txt" copy /Y "%S%\A9Bench.txt" "%P%Saved\ge_p%AD%\" >NUL
copy /Y "%S%\Logs\Aether9.log" "%P%Saved\Logs\A9_ge_p%AD%.log" >NUL
tar -cf "%P%Saved\ge_p%AD%.tar" -C "%P%Saved" ge_p%AD%
findstr /c:"=== Critical error" /c:"Handled ensure" /c:"EKSIK" "%P%Saved\Logs\A9_ge_p%AD%.log" >NUL && echo UYARI VAR p%AD%>> "%D%"
echo KOSU p%AD% bitti %TIME%>> "%D%"
goto :eof
