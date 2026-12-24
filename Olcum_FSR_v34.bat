@echo off
rem Goruntu buyutme olcumu: bes sahne x bes ayar, 1920x1080 tam ekran, 20 sn. Izleyici DEGILDIR.
cd /d "%~dp0"
set "G=%~dp0Aether9_Windows_Demo_v34\Windows"
if not exist "%G%\Aether9.exe" (echo PAKET YOK>> Saved\A9_Gece.txt & goto :eof)
if not exist Saved\FSR_Olcum mkdir Saved\FSR_Olcum
for %%s in (inis us gemi mars toz) do for %%m in (taa80 taa67 tsr67 fsr67 fsr59) do call :o %%s %%m
tar -cf Saved\FSR_Olcum.tar -C Saved FSR_Olcum
echo FSR OLCULDU %TIME%>> Saved\A9_Gece.txt
goto :eof
:o
set "E=-A9TestKayit"
if %1==inis set "E=-A9Yorunge=0"
del /Q "%G%\Aether9\Saved\A9Bench.txt" >NUL 2>&1
rd /S /Q "%G%\Aether9\Saved\Screenshots" 2>NUL
copy /Y "Saved\A9S_f_%1_%2.txt" "%G%\Aether9\Saved\a9_sira.txt" >NUL
start "" /wait "%G%\Aether9.exe" /Game/_Project/Maps/A9_Demo_Kokpit -A9Menu=0 -A9Prolog=0 %E% -fullscreen -enablehighdpi -ResX=1920 -ResY=1080 -ExecCmds="r.SetRes 1920x1080f,a9.Sira a9_sira.txt"
copy /Y "%G%\Aether9\Saved\A9Bench.txt" "Saved\FSR_Olcum\%1_%2.txt" >NUL
for /r "%G%\Aether9\Saved\Screenshots" %%f in (*.png) do copy /Y "%%f" "Saved\FSR_Olcum\%1_%2.png" >NUL
findstr /c:"LogFSR" /c:"LogA9Upscale" "%G%\Aether9\Saved\Logs\Aether9.log" > "Saved\FSR_Olcum\%1_%2.log"
timeout /t 4 /nobreak >NUL
goto :eof
