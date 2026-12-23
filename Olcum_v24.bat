@echo off
rem Aether9 Demo_v24 (rehberli inis + Kolay mod + %%80 TAA) paketli olcum, 1920x1080 tam ekran, a9.Bench 30 sn:
rem 1) ana menu acik  2) -A9Menu=0 (hikaye: yorungeden baslar)  3) -A9Menu=0 -A9Yorunge=0 (900 m alcalma; eski olcumle kiyas)
set "P=%~dp0"
set "G=%P%Aether9_Windows_Demo_v24\Windows"
set "M=/Game/_Project/Maps/A9_Demo_Kokpit"
taskkill /IM UnrealEditor.exe /F >NUL 2>&1
timeout /t 5 /nobreak >NUL
call :olc Menu ""
call :olc Menusuz "-A9Menu=0"
call :olc Menusuz_Alcalma "-A9Menu=0 -A9Yorunge=0"
for %%e in (olYuzey olUs olSeyir olIstasyon) do call :oler %%e
call :olmenu olArsiv
echo BITTI> "%P%OlcumBitti_v24.txt"
goto :eof
:olc
del /Q "%G%\Aether9\Saved\A9Bench.txt" >NUL 2>&1
start "" /wait "%G%\Aether9.exe" %M% %~2 -A9Prolog=0 -fullscreen -enablehighdpi -ResX=1920 -ResY=1080 -ExecCmds="r.SetRes 1920x1080f,r.ScreenPercentage,r.AntiAliasingMethod,a9.Kolay,a9.Rehber,a9.Bench 30 quit"
copy /Y "%G%\Aether9\Saved\A9Bench.txt" "%P%OlcumSonuc_v24_%~1.txt" >NUL
copy /Y "%G%\Aether9\Saved\Logs\Aether9.log" "%P%OlcumOyunLog_v24_%~1.txt" >NUL
timeout /t 5 /nobreak >NUL
goto :eof
:oler
rem Dunya'ya donus: Saved\A9S_%1.txt senaryosu, 12 sn a9.Bench
del /Q "%G%\Aether9\Saved\A9Bench.txt" >NUL 2>&1
copy /Y "%P%Saved\A9S_%1.txt" "%G%\Aether9\Saved\a9_sira.txt" >NUL
start "" /wait "%G%\Aether9.exe" %M% -A9Menu=0 -A9Prolog=0 -A9TestKayit -fullscreen -enablehighdpi -ResX=1920 -ResY=1080 -ExecCmds="r.SetRes 1920x1080f,a9.Sira a9_sira.txt"
copy /Y "%G%\Aether9\Saved\A9Bench.txt" "%P%OlcumSonuc_v24_%1.txt" >NUL
timeout /t 5 /nobreak >NUL
goto :eof
:olmenu
del /Q "%G%\Aether9\Saved\A9Bench.txt" >NUL 2>&1
copy /Y "%P%Saved\A9S_%1.txt" "%G%\Aether9\Saved\a9_sira.txt" >NUL
start "" /wait "%G%\Aether9.exe" %M% -A9Prolog=0 -A9TestKayit -fullscreen -enablehighdpi -ResX=1920 -ResY=1080 -ExecCmds="r.SetRes 1920x1080f,a9.Sira a9_sira.txt"
copy /Y "%G%\Aether9\Saved\A9Bench.txt" "%P%OlcumSonuc_v24_%1.txt" >NUL
timeout /t 5 /nobreak >NUL
goto :eof
