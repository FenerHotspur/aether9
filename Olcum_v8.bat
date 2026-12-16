@echo off
rem Aether9 Demo_v8 (kumanda eslemesi + Ay doku duzeltmesi) paketli olcum, 1920x1080 tam ekran, a9.Bench 30 sn:
rem 1) ana menu acik  2) -A9Menu=0 (hikaye: yorungeden baslar)  3) -A9Menu=0 -A9Yorunge=0 (900 m alcalma; eski olcumle kiyas)
set "P=%~dp0"
set "G=%P%Aether9_Windows_Demo_v8\Windows"
set "M=/Game/_Project/Maps/A9_Demo_Kokpit"
taskkill /IM UnrealEditor.exe /F >NUL 2>&1
timeout /t 5 /nobreak >NUL
call :olc Menu ""
call :olc Menusuz "-A9Menu=0"
call :olc Menusuz_Alcalma "-A9Menu=0 -A9Yorunge=0"
echo BITTI> "%P%OlcumBitti_v8.txt"
goto :eof
:olc
del /Q "%G%\Aether9\Saved\A9Bench.txt" >NUL 2>&1
start "" /wait "%G%\Aether9.exe" %M% %~2 -fullscreen -enablehighdpi -ResX=1920 -ResY=1080 -ExecCmds="r.SetRes 1920x1080f,a9.Bench 30 quit"
copy /Y "%G%\Aether9\Saved\A9Bench.txt" "%P%OlcumSonuc_v8_%~1.txt" >NUL
copy /Y "%G%\Aether9\Saved\Logs\Aether9.log" "%P%OlcumOyunLog_v8_%~1.txt" >NUL
timeout /t 5 /nobreak >NUL
goto :eof
