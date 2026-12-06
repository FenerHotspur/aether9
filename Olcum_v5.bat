@echo off
rem Aether9 Demo_v5 paketli olcum (1920x1080 tam ekran, a9.Bench 30 sn): 1) ana menu acik  2) -A9Menu=0 (hikaye dongusu)
rem Sonuc: OlcumSonuc_v5_Menu.txt, OlcumSonuc_v5_Menusuz.txt (+ oyun gunlukleri)
set "UE=C:\Program Files\Epic Games\UE_5.8"
set "P=%~dp0"
set "G=%P%Aether9_Windows_Demo_v5\Windows"
set "M=/Game/_Project/Maps/A9_Demo_Kokpit"
taskkill /IM UnrealEditor.exe /F >NUL 2>&1
timeout /t 5 /nobreak >NUL
del /Q "%G%\Aether9\Saved\A9Bench.txt" >NUL 2>&1
start "" /wait "%G%\Aether9.exe" %M% -fullscreen -enablehighdpi -ResX=1920 -ResY=1080 -ExecCmds="r.SetRes 1920x1080f,a9.Bench 30 quit"
copy /Y "%G%\Aether9\Saved\A9Bench.txt" "%P%OlcumSonuc_v5_Menu.txt" >NUL
copy /Y "%G%\Aether9\Saved\Logs\Aether9.log" "%P%OlcumOyunLog_v5_Menu.txt" >NUL
timeout /t 5 /nobreak >NUL
del /Q "%G%\Aether9\Saved\A9Bench.txt" >NUL 2>&1
start "" /wait "%G%\Aether9.exe" %M% -A9Menu=0 -fullscreen -enablehighdpi -ResX=1920 -ResY=1080 -ExecCmds="r.SetRes 1920x1080f,a9.Bench 30 quit"
copy /Y "%G%\Aether9\Saved\A9Bench.txt" "%P%OlcumSonuc_v5_Menusuz.txt" >NUL
copy /Y "%G%\Aether9\Saved\Logs\Aether9.log" "%P%OlcumOyunLog_v5_Menusuz.txt" >NUL
echo BITTI> "%P%OlcumBitti_v5.txt"
