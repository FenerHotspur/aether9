@echo off
rem Demo_v43 paketli olcum: yeni Florida haritasi, 1920x1080 tam ekran. Eski haritalar sinanmaz.
set "P=%~dp0"
set "G=%P%Aether9_Windows_Demo_v43\Windows"
set "D=%P%Saved\A9_Gece.txt"
if not exist "%G%\Aether9.exe" (echo PAKET YOK>> "%D%" & goto :eof)
mkdir "%G%\Aether9\Saved" 2>NUL
del /Q "%G%\Aether9\Saved\A9Bench.txt" >NUL 2>&1
copy /Y "%P%Saved\A9S_flp.txt" "%G%\Aether9\Saved\a9_sira.txt" >NUL
start "" /wait "%G%\Aether9.exe" /Game/Florida/Maps/L_A9_Florida -A9Menu=0 -A9Prolog=0 -A9TestKayit -fullscreen -enablehighdpi -ResX=1920 -ResY=1080 -unattended -ExecCmds="r.SetRes 1920x1080f,a9.Sira a9_sira.txt"
copy /Y "%G%\Aether9\Saved\A9Bench.txt" "%P%OlcumSonuc_v43_flp.txt" >NUL
copy /Y "%G%\Aether9\Saved\Logs\Aether9.log" "%P%Saved\Logs\A9_ge_flp.log" >NUL
tar -cf "%P%Saved\ge_flp.tar" -C "%G%\Aether9\Saved" Screenshots
echo OLCUM v43 bitti %TIME%>> "%D%"
